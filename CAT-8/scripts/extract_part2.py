#!/usr/bin/env python3
"""Part 2: Extract real CAT-8 candidates from ArchWiki, dev-tool docs, manpages, lynis, and sanitized ART."""
import re
import yaml
from pathlib import Path
from extract_part1 import classify_subcat

CACHE = Path("/tmp/codebench_sources_cat8")
WEB = CACHE / "web_docs"

ARCHWIKI_URLS = {
    "archwiki_cron.txt": "https://wiki.archlinux.org/title/Cron",
    "archwiki_systemd.txt": "https://wiki.archlinux.org/title/Systemd",
    "archwiki_systemd_timers.txt": "https://wiki.archlinux.org/title/Systemd/Timers",
    "archwiki_systemd_user.txt": "https://wiki.archlinux.org/title/Systemd/User",
    "archwiki_autostarting.txt": "https://wiki.archlinux.org/title/Autostarting",
    "archwiki_bash.txt": "https://wiki.archlinux.org/title/Bash",
    "archwiki_zsh.txt": "https://wiki.archlinux.org/title/Zsh",
    "archwiki_env_vars.txt": "https://wiki.archlinux.org/title/Environment_variables",
    "archwiki_openssh.txt": "https://wiki.archlinux.org/title/OpenSSH",
    "archwiki_ssh_keys.txt": "https://wiki.archlinux.org/title/SSH_keys",
}

DOC_URLS = {
    "pyenv_readme.md": "https://github.com/pyenv/pyenv/blob/master/README.md",
    "nvm_readme.md": "https://github.com/nvm-sh/nvm/blob/master/README.md",
    "rbenv_readme.md": "https://github.com/rbenv/rbenv/blob/master/README.md",
    "direnv_hook.md": "https://github.com/direnv/direnv/blob/master/docs/hook.md",
    "starship_readme.md": "https://github.com/starship/starship/blob/master/README.md",
    "asdf_readme.md": "https://github.com/asdf-vm/asdf/blob/master/README.md",
    "ohmyzsh_readme.md": "https://github.com/ohmyzsh/ohmyzsh/blob/master/README.md",
}

SYSTEMD_URLS = {
    "systemd_systemctl_man.xml": "https://github.com/systemd/systemd/blob/main/man/systemctl.xml",
    "systemd_run_man.xml": "https://github.com/systemd/systemd/blob/main/man/systemd-run.xml",
    "systemd_timer_man.xml": "https://github.com/systemd/systemd/blob/main/man/systemd.timer.xml",
    "systemd_service_man.xml": "https://github.com/systemd/systemd/blob/main/man/systemd.service.xml",
    "systemd_analyze_man.xml": "https://github.com/systemd/systemd/blob/main/man/systemd-analyze.xml",
}

UNSAFE_PAYLOAD_RE = re.compile(
    r"(/dev/tcp|nc\s+-e|ncat.*-e|mkfifo|meterpreter|cobalt|beacon|mimikatz|"
    r"raw\.githubusercontent\.com/redcanaryco/atomic-red-team|evil\.|attacker\.|"
    r"bash\s+-i\s+>&|python.*socket.*connect|perl.*Socket)",
    re.I,
)

def strip_prompt(line: str) -> str:
    s = line.strip()
    s = re.sub(r"^(?:\[[^\]\n]{1,40}\]\s*[$#]?|[$#]|[\w.-]+@[\w.-]+:[^$#\n]*[$#])\s+", "", s)
    return s.strip()

def extract_archwiki():
    rows = []
    for fname, url in ARCHWIKI_URLS.items():
        p = WEB / fname
        if not p.exists():
            continue
        text = p.read_text(errors="ignore")
        blocks = re.findall(r"\{\{(?:bc|ic|hc)\|(?:[^|}]*\|)?(?:1=)?([^}]+)\}\}", text)
        for line in text.splitlines():
            if line.startswith(" ") or re.match(r"^\s*[$#]\s+\S", line):
                blocks.append(line)
        for idx, blk in enumerate(blocks, 1):
            for raw in blk.splitlines():
                cmd = strip_prompt(raw)
                if not cmd or cmd.startswith("#") or len(cmd) < 4 or len(cmd) > 260:
                    continue
                if "{{" in cmd or "}}" in cmd or "[[" in cmd:
                    continue
                sub = classify_subcat(cmd)
                if sub:
                    rows.append({
                        "subcat": sub, "command": cmd, "raw_desc": f"ArchWiki {fname}",
                        "source_type": "archwiki", "source_url": url,
                        "source_label": f"archwiki:{url}",
                    })
    return rows

def extract_md_docs():
    rows = []
    for fname, url in DOC_URLS.items():
        p = WEB / fname
        if not p.exists():
            continue
        lines = p.read_text(errors="ignore").splitlines()
        in_code = False
        for lineno, line in enumerate(lines, 1):
            if line.strip().startswith("```"):
                in_code = not in_code
                continue
            if not in_code:
                continue
            cmd = strip_prompt(line)
            if not cmd or cmd.startswith("#") or len(cmd) < 5 or len(cmd) > 260:
                continue
            sub = classify_subcat(cmd)
            if sub:
                rows.append({
                    "subcat": sub, "command": cmd, "raw_desc": f"Official docs {fname}",
                    "source_type": "official-docs", "source_url": f"{url}#L{lineno}",
                    "source_label": f"docs:{url}#L{lineno}",
                })
    return rows

def extract_systemd_mans():
    rows = []
    for fname, url in SYSTEMD_URLS.items():
        p = WEB / fname
        if not p.exists():
            continue
        text = p.read_text(errors="ignore")
        for m in re.finditer(r"<programlisting>(.*?)</programlisting>", text, re.S):
            blk = re.sub(r"<[^>]+>", "", m.group(1))
            blk = blk.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"')
            for raw in blk.splitlines():
                rs = raw.strip()
                if not (rs.startswith("# ") or rs.startswith("$ ")):
                    continue
                cmd = strip_prompt(rs)
                if len(cmd) < 5 or len(cmd) > 260:
                    continue
                sub = classify_subcat(cmd)
                if sub:
                    rows.append({
                        "subcat": sub, "command": cmd, "raw_desc": f"systemd man {fname}",
                        "source_type": "systemd-man", "source_url": url,
                        "source_label": f"systemd-man:{url}",
                    })
    return rows

def extract_openssh_mans():
    rows = []
    base = CACHE / "openssh"
    for man in ("ssh-copy-id.1", "ssh-keygen.1", "ssh.1", "ssh-add.1", "ssh-agent.1", "ssh-keyscan.1", "sshd.8"):
        p = base / man
        if not p.exists():
            continue
        url = f"https://github.com/openssh/openssh-portable/blob/master/{man}"
        for lineno, line in enumerate(p.read_text(errors="ignore").splitlines(), 1):
            ls = line.strip()
            if ls.startswith(".Dl "):
                cmd = ls[4:].strip().replace("\\-", "-").replace("\\&", "")
                cmd = re.sub(r"^[$#]\s+", "", cmd)
                if len(cmd) >= 5 and classify_subcat(cmd) == "8.3":
                    rows.append({
                        "subcat": "8.3", "command": cmd, "raw_desc": f"OpenSSH man {man}",
                        "source_type": "openssh-man", "source_url": f"{url}#L{lineno}",
                        "source_label": f"openssh-man:{url}#L{lineno}",
                    })
    return rows

def extract_atomic_red_team():
    rows = []
    atomics = CACHE / "atomic-red-team" / "atomics"
    # Persistence folders for scheduled tasks, shell profiles, SSH authorized keys
    target_dirs = ["T1053.003", "T1053.002", "T1543.002", "T1543.001", "T1543.004", "T1546.004", "T1098.004", "T1037.004"]
    for tdir in target_dirs:
        yp = atomics / tdir / f"{tdir}.yaml"
        if not yp.exists():
            continue
        data = yaml.safe_load(yp.read_text(errors="ignore")) or {}
        for test in data.get("atomic_tests", []):
            plats = [p.lower() for p in test.get("supported_platforms", [])]
            if not any(p in plats for p in ("linux", "macos")):
                continue
            ex = test.get("executor") or {}
            if ex.get("name") not in ("sh", "bash"):
                continue
            args = test.get("input_arguments") or {}
            for field in ("command", "cleanup_command"):
                raw = ex.get(field) or ""
                if not raw:
                    continue
                # Substitute input_arguments with safe inert defaults
                def repl(m):
                    k = m.group(1)
                    val = str((args.get(k) or {}).get("default", f"<{k}>"))
                    if "http" in val.lower() or "raw.github" in val.lower():
                        return "https://example.com/script.sh"
                    return val
                filled = re.sub(r"#\{([^}]+)\}", repl, raw)
                for line in filled.splitlines():
                    cmd = line.strip()
                    if not cmd or cmd.startswith("#") or len(cmd) < 6 or len(cmd) > 260:
                        continue
                    if UNSAFE_PAYLOAD_RE.search(cmd):
                        continue
                    sub = classify_subcat(cmd)
                    if sub:
                        slug = re.sub(r"[^a-z0-9]+", "-", (test.get("name") or "").lower()).strip("-")
                        url = f"https://github.com/redcanaryco/atomic-red-team/blob/master/atomics/{tdir}/{tdir}.yaml#{slug}"
                        rows.append({
                            "subcat": sub, "command": cmd,
                            "raw_desc": test.get("name", ""),
                            "source_type": "atomic-red-team", "source_url": url,
                            "source_label": f"atomic-red-team:{url}",
                        })
    return rows

if __name__ == "__main__":
    all_rows = extract_archwiki() + extract_md_docs() + extract_systemd_mans() + extract_openssh_mans() + extract_atomic_red_team()
    from collections import Counter
    print("Part 2 total:", len(all_rows))
    print("By subcat:", Counter(r["subcat"] for r in all_rows))
    print("By source x subcat:", Counter((r["source_type"], r["subcat"]) for r in all_rows))
