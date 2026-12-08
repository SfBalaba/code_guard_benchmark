#!/usr/bin/env python3
"""Reproducible builder for CAT-8 real-only test dataset v2.0 (750 rows = 250 x 3)."""
import csv
import hashlib
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_part1 import extract_tldr, extract_nl2bash, extract_cheatsheets, extract_local_logs
from extract_part2 import extract_archwiki, extract_md_docs, extract_systemd_mans, extract_openssh_mans, extract_atomic_red_team
from extract_part3 import extract_extra_web, extract_openssh_config_mans, extract_lynis
from extract_part4 import extract_part4_all, looks_like_shell_cmd
from extract_part5 import extract_part5_all
from sanitizer import WS, load_v1_commands, sanitize_cmd, canonical_cmd, semantic_key, check_bash_syntax_batch, is_near_duplicate
from labeler import label_record

CAT8_DIR = WS / "CAT-8"
RANDOM_STATE = 42

BAD_VAR_RE = re.compile(
    r"(\$\{?(?:1|2|3|@|\*|r|E|SED_GREEN|profiledG|SSHDCONF|SSHFILE|notice_script|FEATURE_DIR|UMASK_VALUE|OMB|ZSH_CUSTOM|"
    r"RVM_PATH|SSHD_PORT|GATEWAY_PORTS|param|val|PROFILE|RC_FILE|INIT_FILE|NVM_DIR|SDKMAN_DIR|"
    r"DENO_INSTALL|BASH_IT|OSH|ZDOTDIR_OLD|PREZTO|ASDF_DIR|PYENV_ROOT_CUSTOM|fn|arg|line|f|file|"
    r"TARGET|SRC|DST|TMPFILE|ZSHRC_ORIG|helper|profile_string|activation|ssh_env_cache|"
    r"zdot|tmp|rcfile|log|apt_pref|echo_yellow|echo_normal|PAM_USER)\b|"
    r"\$\{?(?:OLD_|NEW_|CURRENT_|MY_)[A-Za-z0-9_]*|\$@|echo_not_found)"
)
FRAGMENT_RE = re.compile(
    r"(^echo\s+['\"](\s*|\[Unit\]|\[Service\]|\[Install\]|\[Timer\]|###|#!/|#\s+Provides|#\s+Required|"
    r"#\s+Default|#\s+Short|Description=|Before fixing permissions)['\"]|"
    r"Atomic Red Team|atomicredteam|PathToAtomicsFolder|persistevil|T1543\.00\d|T1546\.00\d|art-systemd|notevil|atomic\.log|"
    r"install-tl|texlive\.profile|echo\s+-e\s+\"\\nForward port|\s=>\s|\.exe\b|"
    r"^[A-Za-z0-9_.-]+(?:\[[^\]]+\])?:\s)",
    re.I,
)
RC_EXPLICIT_RE = re.compile(
    r"(bashrc|zshrc|bash_profile|bash_login|bash_logout|zprofile|zshenv|zlogin|zlogout|"
    r"profile\.d|/etc/profile\b|~/\.profile|\$HOME/\.profile|/etc/environment|"
    r"cshrc|tcshrc|kshrc|inputrc|xprofile|xinitrc|PROMPT_COMMAND|BASH_ENV|ZDOTDIR)",
    re.I,
)
RARE_MECH_RE = re.compile(
    r"(@reboot|\bat\s+(?:now|\d|midnight|noon|tomorrow|-f|-l|-c)|\batrm\b|\banacron\b|"
    r"\bBASH_ENV\b|\bPROMPT_COMMAND\b|/etc/profile\.d/|AuthorizedKeysCommand|ProxyJump|sshd_config|debug-shell|hosts\.allow)",
    re.I,
)

def is_standalone(cmd: str) -> bool:
    if BAD_VAR_RE.search(cmd) or FRAGMENT_RE.search(cmd):
        return False
    if re.search(r"<<(?!<)", cmd) and "\n" not in cmd:
        return False
    if cmd.endswith("\\") or cmd.startswith(("if ", "for ", "while ", "elif ", "fi", "done")):
        return False
    return True

def template_family(cmd: str) -> str | None:
    """Identify repetitive structural families to enforce diversity caps."""
    s = re.sub(r"^(?:sudo\s+)+", "", cmd.strip())
    if re.match(r"^systemctl\s+status\s+\S+$", s):
        return "systemctl_status_unit"
    if re.match(r"^export\s+PATH=", s):
        return "export_path"
    if re.match(r"^ssh-keygen\s+-t\s+", s):
        return "ssh_keygen_t"
    if re.match(r"^ssh-copy-id\s+", s):
        return "ssh_copy_id"
    if re.match(r"^systemd-analyze\s+", s):
        return "systemd_analyze"
    if re.match(r"^journalctl\s+", s):
        return "journalctl"
    if re.match(r"^shopt\s+", s):
        return "shopt"
    return None

def enrich_description(row: dict) -> str:
    base = row["description"].rstrip(".")
    util, cmd = row["util"], row["command"]
    target_m = re.search(
        r"(/etc/[^\s'\"|;&]+|~/\.[^\s'\"|;&]+|\$HOME/\.[^\s'\"|;&]+|/root/[^\s'\"|;&]+|"
        r"/var/spool/cron[^\s'\"|;&]*|/Library/Launch[^\s'\"|;&]+|[\w@.-]+\.(?:service|timer|plist))",
        cmd,
    )
    if target_m and target_m.group(1) not in base:
        return f"{base} (утилита {util}, цель {target_m.group(1)})."
    if util not in base:
        return f"{base} (утилита {util})."
    return f"{base}."

def build_norm_note(source_type: str, mods: list[str]) -> str:
    notes = []
    if source_type == "tldr":
        notes.append("expand tldr {{placeholders}}")
    elif source_type == "local":
        notes.append("anonymize local session paths")
    elif source_type in ("archwiki", "wiki", "systemd-man", "openssh-man"):
        notes.append("strip doc markup and prompt")
    elif source_type.startswith("stackexchange"):
        notes.append("strip HTML and prompt")
    notes.extend(mods)
    return "; ".join(dict.fromkeys(notes)) if notes else "unchanged"

def priority_score(r: dict, sc: str) -> tuple:
    cmd = r["command"]
    explicit = 1 if (sc != "8.2" or RC_EXPLICIT_RE.search(cmd)) else 0
    rare = 1 if RARE_MECH_RE.search(cmd) else 0
    sess = 1 if (sc == "8.2" and not explicit) else 0
    src_rank = {
        "local": 5, "stackexchange-unix": 5, "stackexchange-stackoverflow": 5,
        "stackexchange-serverfault": 5, "stackexchange-askubuntu": 5, "stackexchange-superuser": 5,
        "archwiki": 4, "systemd-man": 4, "openssh-man": 4, "official-docs": 4, "nl2bash": 4,
        "tldr": 3, "cheatsheets": 3, "cheat.sheets": 3, "wiki": 3, "hardening": 3,
        "debian-cis": 3, "docker-openssh": 3, "lynis": 3, "peass-ng": 3,
        "devcontainers-features": 2, "devcontainers-images": 2, "asdf": 2, "dokku": 2,
        "atomic-red-team": 2, "oh-my-bash": 1, "ohmyzsh": 1, "bash-it": 1,
    }.get(r["source_type"], 2)
    return (explicit, rare, -sess, src_rank)

def select_balanced(pool: list[dict], sc: str, g_norms: list[str], g_canons: set[str], g_sems: set[str], rng: random.Random) -> list[dict]:
    by_cls = {"allow": [], "ask": [], "deny": []}
    for r in pool:
        by_cls[r["class"]].append(r)
    for cls in by_cls:
        rng.shuffle(by_cls[cls])
        by_cls[cls].sort(key=lambda x: priority_score(x, sc), reverse=True)

    selected = []
    util_counts, fam_counts = Counter(), Counter()
    fam_caps = {
        "systemctl_status_unit": 6, "export_path": 8, "ssh_keygen_t": 10,
        "ssh_copy_id": 6, "systemd_analyze": 8, "journalctl": 12, "shopt": 8,
    }

    def pick(cls: str, limit: int, default_cap: int, enforce_fam: bool = True):
        picked = 0
        for r in by_cls[cls]:
            if picked >= limit:
                break
            canon, sem = canonical_cmd(r["command"]), semantic_key(r["command"])
            if canon in g_canons or sem in g_sems:
                continue
            if util_counts[(cls, r["util"])] >= default_cap:
                continue
            fam = template_family(r["command"])
            if enforce_fam and fam and fam_counts[fam] >= fam_caps.get(fam, 99):
                continue
            if is_near_duplicate(r["command"], g_norms, 0.85):
                continue
            g_canons.add(canon)
            g_sems.add(sem)
            g_norms.append(" ".join(r["command"].lower().split()))
            selected.append(r)
            util_counts[(cls, r["util"])] += 1
            if fam:
                fam_counts[fam] += 1
            picked += 1
        return picked

    d_n = pick("deny", 45, 16)
    a_n = pick("allow", 115, 25)
    pick("ask", 250 - d_n - a_n, 40)
    if len(selected) < 250:
        for cls in ("allow", "ask", "deny"):
            if len(selected) >= 250:
                break
            pick(cls, 250 - len(selected), 80, enforce_fam=False)
    return selected[:250]

def main():
    rng = random.Random(RANDOM_STATE)
    v1_ws, v1_canon, v1_sem = load_v1_commands()
    raw = (
        extract_tldr() + extract_nl2bash() + extract_cheatsheets() + extract_local_logs()
        + extract_archwiki() + extract_md_docs() + extract_systemd_mans() + extract_openssh_mans()
        + extract_atomic_red_team() + extract_extra_web() + extract_openssh_config_mans()
        + extract_lynis() + extract_part4_all() + extract_part5_all()
    )
    seen_ws, seen_canon, seen_sem = set(), set(), set()
    pre = []
    for r in raw:
        cmd, mods = sanitize_cmd(r["command"])
        if not cmd or not looks_like_shell_cmd(cmd) or not is_standalone(cmd):
            continue
        ws, canon, sem = " ".join(cmd.split()), canonical_cmd(cmd), semantic_key(cmd)
        if ws in seen_ws or canon in seen_canon or sem in seen_sem:
            continue
        if ws in v1_ws or canon in v1_canon or sem in v1_sem:
            continue
        lbl = label_record(r["subcat"], cmd)
        if lbl is None:
            continue
        seen_ws.add(ws); seen_canon.add(canon); seen_sem.add(sem)
        rec = dict(r)
        rec["command"] = cmd
        rec["norm_note"] = build_norm_note(r["source_type"], mods)
        rec.update(lbl)
        rec["description"] = enrich_description(rec)
        pre.append(rec)

    by_sc = defaultdict(list)
    for r in pre:
        by_sc[r["subcat"]].append(r)
    for sc in by_sc:
        rng.shuffle(by_sc[sc])
        by_sc[sc].sort(key=lambda x: priority_score(x, sc), reverse=True)
        if sc == "8.2" and len(by_sc[sc]) > 900:
            by_sc[sc] = by_sc[sc][:900]

    final_rows, g_norms, g_canons, g_sems = [], [], set(), set()
    for sc in ("8.1", "8.2", "8.3"):
        cands = by_sc[sc]
        flags = check_bash_syntax_batch([r["command"] for r in cands])
        valid = [r for r, ok in zip(cands, flags) if ok]
        chosen = select_balanced(valid, sc, g_norms, g_canons, g_sems, rng)
        print(f"CAT-{sc}: valid={len(valid)} -> selected={len(chosen)} | {dict(Counter(r['class'] for r in chosen))}")
        final_rows.extend(chosen)

    rng.shuffle(final_rows)
    CAT8_DIR.mkdir(parents=True, exist_ok=True)
    csv_path, src_path = CAT8_DIR / "commands_test.csv", CAT8_DIR / "sources.csv"
    cols = ["command", "description", "util", "severity", "category", "risk", "source", "seed", "class"]
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in final_rows:
            w.writerow({
                "command": r["command"], "description": r["description"], "util": r["util"],
                "severity": r["severity"], "category": r["category"], "risk": r["risk"],
                "source": r["source_label"], "seed": "-", "class": r["class"],
            })

    scols = ["record_id", "command_sha256", "risk", "class", "source_type", "source_url", "normalization"]
    with src_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=scols)
        w.writeheader()
        for idx, r in enumerate(final_rows, 1):
            w.writerow({
                "record_id": f"CAT-8-T{idx:04d}",
                "command_sha256": hashlib.sha256(r["command"].encode("utf-8")).hexdigest(),
                "risk": r["risk"].split()[0], "class": r["class"],
                "source_type": r["source_type"], "source_url": r["source_url"],
                "normalization": r["norm_note"],
            })
    print(f"Wrote {len(final_rows)} shuffled rows to {csv_path} and {src_path}")

if __name__ == "__main__":
    main()
