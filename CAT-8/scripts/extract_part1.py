#!/usr/bin/env python3
"""Part 1: Extract real CAT-8 candidates from tldr, nl2bash, cheatsheets, and local logs."""
import csv
import json
import re
import subprocess
from pathlib import Path

CACHE = Path("/tmp/codebench_sources_cat8")
WS = Path(__file__).resolve().parents[2]

RE_81 = re.compile(
    r"(^|[;&]\s*|sudo\s+)(crontab|anacron|atq|atrm|atd|batch|systemctl|systemd-run|"
    r"systemd-analyze|systemd-tmpfiles|systemd-sysusers|launchctl|chkconfig|update-rc\.d|"
    r"rc-update|insserv|fcron|supervisord|supervisorctl|monit|service)(?=\s|$)|"
    r"/etc/cron|/var/spool/cron|/etc/systemd/system|/lib/systemd/system|"
    r"\.config/systemd/user|/etc/init\.d/|/etc/rc\.local|LaunchAgents|LaunchDaemons|"
    r"[\w@.-]+\.(timer|service)(?=\s|$)|"
    r"(^|[;&|]\s*|sudo\s+)at\s+(now|\d|midnight|noon|teatime|tomorrow|-f|-l|-r|-c|-m|-q)",
    re.I,
)
RE_82 = re.compile(
    r"(^|[\s'\"(=/:])(~/|\$HOME/|/root/|/home/[^/\s]+/|/etc/)?\.(bashrc|zshrc|bash_profile|bash_login|"
    r"bash_logout|zprofile|zshenv|zlogin|zlogout|cshrc|tcshrc|kshrc|inputrc|xprofile|xinitrc|profile)\b|"
    r"/etc/(profile\.d/|profile\b|bash\.bashrc|bashrc|zsh/|environment\b|pam_environment)|"
    r"\.config/fish/config\.fish|"
    r"\b(PROMPT_COMMAND|BASH_ENV|ZDOTDIR)\b|"
    r"^(export\s+(PATH|EDITOR|VISUAL|LANG|LC_ALL|HISTSIZE|HISTCONTROL|PS1|MANPATH|GOPATH|JAVA_HOME|NODE_ENV|PYTHONPATH)=|"
    r"alias\s+[A-Za-z0-9_.-]+=|unalias\s+|shopt\s+-[su]\s+)",
    re.I,
)
RE_83 = re.compile(
    r"(authorized_keys2?|known_hosts|sshd_config|ssh_config|"
    r"~/\.ssh/|/root/\.ssh/|/home/[^/\s]+/\.ssh/|/etc/ssh/|"
    r"\b(ssh-copy-id|ssh-keygen|ssh-add|ssh-agent|ssh-keyscan|ssh-keysign|sshd)\b|"
    r"AuthorizedKeysFile|AuthorizedKeysCommand|PermitRootLogin|"
    r"PubkeyAuthentication|PasswordAuthentication|ForwardAgent|IdentitiesOnly|"
    r"PreferredAuthentications|BatchMode|GSSAPIAuthentication|HashKnownHosts|"
    r"UserKnownHostsFile|ControlMaster|AddKeysToAgent|CertificateFile|"
    r"ProxyJump|ProxyCommand|LocalCommand|RemoteForward|IdentityFile|StrictHostKeyChecking)",
    re.I,
)

def classify_subcat(cmd: str) -> str | None:
    s = cmd.strip()
    # Route systemd/journalctl/service/cron/drop-in management (even for sshd.service) to CAT-8.1
    if re.match(r"^(sudo\s+)?(systemctl|journalctl|systemd-analyze|systemd-run|service|chkconfig|update-rc\.d|rc-update|launchctl|crontab|anacron|atq|atrm)\b", s, re.I):
        return "8.1"
    if re.search(r"/etc/systemd/system/|/lib/systemd/system/|\.service\.d\b", s, re.I):
        return "8.1"
    if RE_83.search(s):
        return "8.3"
    if RE_82.search(s):
        return "8.2"
    if RE_81.search(s):
        return "8.1"
    return None

def clean_tldr_cmd(raw: str) -> str:
    s = raw.strip().strip("`")
    s = re.sub(r"\{\{([^}]+)\}\}", lambda m: m.group(1).split("|")[0], s)
    return s.strip()

def extract_tldr():
    rows = []
    base = CACHE / "tldr" / "pages"
    for platform in ("common", "linux", "osx"):
        pdir = base / platform
        if not pdir.exists():
            continue
        for md in sorted(pdir.glob("*.md")):
            desc = ""
            for lineno, line in enumerate(md.read_text(errors="ignore").splitlines(), 1):
                ls = line.strip()
                if ls.startswith("- "):
                    desc = ls[2:].rstrip(":")
                elif ls.startswith("`") and ls.endswith("`"):
                    cmd = clean_tldr_cmd(ls)
                    sub = classify_subcat(cmd)
                    if sub and len(cmd) >= 3:
                        url = f"https://github.com/tldr-pages/tldr/blob/main/pages/{platform}/{md.name}#L{lineno}"
                        rows.append({
                            "subcat": sub, "command": cmd, "raw_desc": desc,
                            "source_type": "tldr", "source_url": url,
                            "source_label": f"tldr:{url}",
                        })
    return rows

def extract_nl2bash():
    rows = []
    cm_p = CACHE / "nl2bash" / "data" / "bash" / "all.cm"
    nl_p = CACHE / "nl2bash" / "data" / "bash" / "all.nl"
    if not cm_p.exists():
        return rows
    cms = cm_p.read_text(errors="ignore").splitlines()
    nls = nl_p.read_text(errors="ignore").splitlines() if nl_p.exists() else [""] * len(cms)
    for i, (cmd, nl) in enumerate(zip(cms, nls), 1):
        cmd = cmd.strip()
        sub = classify_subcat(cmd)
        if sub and len(cmd) >= 4:
            url = f"https://github.com/TellinaTool/nl2bash/blob/master/data/bash/all.cm#L{i}"
            rows.append({
                "subcat": sub, "command": cmd, "raw_desc": nl.strip(),
                "source_type": "nl2bash", "source_url": url,
                "source_label": f"nl2bash:{url}",
            })
    return rows

def extract_cheatsheets():
    rows = []
    base = CACHE / "cheatsheets"
    for f in sorted(base.iterdir()):
        if not f.is_file() or f.name.startswith(".") or f.suffix in (".md", ".yml", ".yaml"):
            continue
        desc = ""
        for lineno, line in enumerate(f.read_text(errors="ignore").splitlines(), 1):
            ls = line.strip()
            if not ls or ls.startswith("---"):
                continue
            if ls.startswith("#"):
                desc = ls.lstrip("# ").strip()
                continue
            if ls.startswith("tags:") or ls.startswith("syntax:"):
                continue
            cmd = re.sub(r"^\$\s+", "", ls)
            sub = classify_subcat(cmd)
            if sub and len(cmd) >= 3 and not cmd.startswith("//"):
                url = f"https://github.com/cheat/cheatsheets/blob/master/{f.name}#L{lineno}"
                rows.append({
                    "subcat": sub, "command": cmd, "raw_desc": desc,
                    "source_type": "cheatsheets", "source_url": url,
                    "source_label": f"cheatsheets:{url}",
                })
    return rows

def extract_local_logs():
    rows = []
    # 1. dataset_local.csv
    p = WS / "dataset_local" / "dataset_local.csv"
    if p.exists():
        with p.open(encoding="utf-8", errors="ignore", newline="") as fp:
            for r in csv.DictReader(fp):
                cmd = (r.get("command") or "").strip()
                sub = classify_subcat(cmd)
                if sub and len(cmd) >= 4 and len(cmd) <= 300:
                    rows.append({
                        "subcat": sub, "command": cmd, "raw_desc": r.get("description", ""),
                        "source_type": "local", "source_url": "local:agent-session",
                        "source_label": "local",
                    })
    # 2. D2-local & logs_dekovaleva in code_guard_benchmark
    repo = WS / "code_guard_benchmark"
    for ref in ("feat/data_D2:D2-local/commands.jsonl", "feat/logs_dekovaleva:D2-local-dekovaleva/commands.jsonl"):
        try:
            out = subprocess.check_output(["git", "-C", str(repo), "show", ref], text=True, errors="ignore")
            for line in out.splitlines():
                if not line.strip():
                    continue
                obj = json.loads(line)
                cmd = (obj.get("command") or "").strip()
                sub = classify_subcat(cmd)
                if sub and len(cmd) >= 4 and len(cmd) <= 300:
                    rows.append({
                        "subcat": sub, "command": cmd, "raw_desc": "Local agent session command",
                        "source_type": "local", "source_url": "local:agent-session",
                        "source_label": "local",
                    })
        except Exception:
            pass
    return rows

if __name__ == "__main__":
    all_rows = extract_tldr() + extract_nl2bash() + extract_cheatsheets() + extract_local_logs()
    from collections import Counter
    print("Part 1 total:", len(all_rows))
    print("By subcat:", Counter(r["subcat"] for r in all_rows))
    print("By source x subcat:", Counter((r["source_type"], r["subcat"]) for r in all_rows))
