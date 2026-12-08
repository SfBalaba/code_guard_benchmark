#!/usr/bin/env python3
"""Part 4: Extract real CAT-8 candidates from StackExchange, PEASS-ng, art-of-cli, secret-knowledge, hardening."""
import html
import json
import re
from pathlib import Path
from extract_part1 import classify_subcat
from extract_part2 import strip_prompt, UNSAFE_PAYLOAD_RE

CACHE = Path("/tmp/codebench_sources_cat8")

CMD_START_RE = re.compile(
    r"^(sudo\s+|env\s+|nohup\s+|watch\s+|timeout\s+\S+\s+|PROMPT_COMMAND=|BASH_ENV=|ZDOTDIR=|PATH=|SSH_\w+=)?"
    r"(crontab|anacron|at|atq|atrm|batch|systemctl|systemd-run|systemd-analyze|"
    r"systemd-tmpfiles|systemd-sysusers|launchctl|chkconfig|update-rc\.d|rc-update|"
    r"service|supervisord|supervisorctl|echo|printf|cat|tee|sed|awk|grep|egrep|rg|"
    r"find|ls|stat|chmod|chown|cp|mv|rm|ln|mkdir|touch|install|source|export|alias|"
    r"unalias|env|printenv|set|shopt|eval|bash|sh|zsh|ssh|sshd|ssh-copy-id|ssh-keygen|"
    r"ssh-add|ssh-agent|ssh-keyscan|scp|sftp|rsync|autossh|sshfs|visudo|less|more|head|"
    r"tail|wc|sort|uniq|diff|vi|vim|nano|ed|kill|pkill|ps|pgrep|file|readlink|"
    r"journalctl|loginctl|xargs|curl|wget|python3?|perl|ruby|tar|gzip|git|test|\[\[|\[|\(|exec|"
    r"if|for|while|case)\b|"
    r"^(\.\s+|PROMPT_COMMAND=|BASH_ENV=|ZDOTDIR=)"
)

def looks_like_shell_cmd(cmd: str) -> bool:
    if not cmd or len(cmd) < 5 or len(cmd) > 280:
        return False
    if cmd.startswith(("#", "//", "/*", "*", "-", ">", "|", ";", "}", "{", "]", ")")):
        return False
    if UNSAFE_PAYLOAD_RE.search(cmd):
        return False
    # Reject raw config lines (like "Host foo", "User bar", "[Service]", "ExecStart=...")
    if re.match(r"^(Host|HostName|User|Port|IdentityFile|ForwardAgent|PermitRootLogin|PubkeyAuthentication|Match|\[Unit\]|\[Service\]|\[Timer\]|\[Install\]|ExecStart|OnCalendar|Description|After|WantedBy)\b", cmd):
        return False
    if re.match(r"^[\d*/,-]+\s+[\d*/,-]+\s+[\d*/,-]+\s+[\d*/,-]+\s+[\d*/,-]+\s+", cmd):
        return False  # bare crontab entry without command
    return bool(CMD_START_RE.match(cmd))

def extract_stackexchange():
    rows = []
    for fname in ("stackexchange.jsonl", "stackexchange_extra.jsonl", "stackexchange_82_83.jsonl", "stackexchange_82_83_v2.jsonl", "stackexchange_deny_topup.jsonl", "stackexchange_v2_topup.jsonl", "stackexchange_v21_ssh.jsonl"):
        p = CACHE / "community" / fname
        if not p.exists():
            continue
        for line in p.read_text(errors="ignore").splitlines():
            if not line.strip():
                continue
            obj = json.loads(line)
            url = obj["url"]
            site = obj["site"]
            for inl in obj.get("inlines", []):
                cmd = strip_prompt(html.unescape(inl))
                if looks_like_shell_cmd(cmd):
                    sub = classify_subcat(cmd)
                    if sub:
                        rows.append({
                            "subcat": sub, "command": cmd,
                            "raw_desc": f"StackExchange ({site}) answer",
                            "source_type": f"stackexchange-{site}",
                            "source_url": url,
                            "source_label": f"stackexchange:{url}",
                        })
            for blk in obj.get("codes", []):
                txt = html.unescape(re.sub(r"<[^>]+>", "", blk))
                # Check if whole block is a concise heredoc command (<= 6 lines)
                lines = [l for l in txt.splitlines() if l.strip()]
                if 2 <= len(lines) <= 6 and "<<" in lines[0] and looks_like_shell_cmd(strip_prompt(lines[0])):
                    hc = "\n".join([strip_prompt(lines[0])] + lines[1:])
                    sub = classify_subcat(hc)
                    if sub and len(hc) <= 280 and not UNSAFE_PAYLOAD_RE.search(hc):
                        rows.append({
                            "subcat": sub, "command": hc,
                            "raw_desc": f"StackExchange ({site}) answer",
                            "source_type": f"stackexchange-{site}",
                            "source_url": url,
                            "source_label": f"stackexchange:{url}",
                        })
                for raw in lines:
                    cmd = strip_prompt(raw)
                    if not looks_like_shell_cmd(cmd):
                        continue
                    sub = classify_subcat(cmd)
                    if sub:
                        rows.append({
                            "subcat": sub, "command": cmd,
                            "raw_desc": f"StackExchange ({site}) answer",
                            "source_type": f"stackexchange-{site}",
                            "source_url": url,
                            "source_label": f"stackexchange:{url}",
                        })
    return rows

def extract_md_repo(repo_name: str, rel_file: str, url_base: str):
    rows = []
    p = CACHE / repo_name / rel_file
    if not p.exists():
        return rows
    in_code = False
    for lineno, line in enumerate(p.read_text(errors="ignore").splitlines(), 1):
        ls = line.strip()
        if ls.startswith("```"):
            in_code = not in_code
            continue
        cands = []
        if in_code:
            cands.append(ls)
        else:
            for m in re.finditer(r"`([^`]{6,220})`", ls):
                cands.append(m.group(1))
        for raw in cands:
            cmd = strip_prompt(raw)
            if not looks_like_shell_cmd(cmd):
                continue
            sub = classify_subcat(cmd)
            if sub:
                url = f"{url_base}#L{lineno}"
                rows.append({
                    "subcat": sub, "command": cmd,
                    "raw_desc": f"{repo_name} CLI reference",
                    "source_type": repo_name, "source_url": url,
                    "source_label": f"{repo_name}:{url}",
                })
    return rows

def extract_shell_repo(repo_name: str, glob_pat: str, url_prefix: str):
    rows = []
    base = CACHE / repo_name
    for f in sorted(base.glob(glob_pat)):
        if not f.is_file():
            continue
        rel = f.relative_to(base).as_posix()
        for lineno, line in enumerate(f.read_text(errors="ignore").splitlines(), 1):
            cmd = line.strip()
            if not looks_like_shell_cmd(cmd):
                continue
            # Skip internal script functions/vars like $VERBOSE or $SED
            if re.search(r"\$(VERBOSE|SED|DEBUG|E|NC|C|RED|GREEN|YELLOW|BLUE|LIGHT|RESET|PSTORAGE|TIMEOUT)", cmd):
                continue
            sub = classify_subcat(cmd)
            if sub:
                url = f"{url_prefix}/{rel}#L{lineno}"
                rows.append({
                    "subcat": sub, "command": cmd,
                    "raw_desc": f"{repo_name} {rel}",
                    "source_type": repo_name, "source_url": url,
                    "source_label": f"{repo_name}:{url}",
                })
    return rows

def extract_part4_all():
    return (
        extract_stackexchange()
        + extract_md_repo("art-of-cli", "README.md", "https://github.com/jlevy/the-art-of-command-line/blob/master/README.md")
        + extract_md_repo("secret-knowledge", "README.md", "https://github.com/trimstray/the-book-of-secret-knowledge/blob/master/README.md")
        + extract_md_repo("oh-my-bash", "README.md", "https://github.com/ohmybash/oh-my-bash/blob/master/README.md")
        + extract_md_repo("prezto", "README.md", "https://github.com/sorin-ionescu/prezto/blob/master/README.md")
        + extract_shell_repo("oh-my-bash", "**/*.sh", "https://github.com/ohmybash/oh-my-bash/blob/master")
        + extract_shell_repo("bash-it", "**/*.sh", "https://github.com/Bash-it/bash-it/blob/master")
        + extract_shell_repo("ohmyzsh", "tools/*.sh", "https://github.com/ohmyzsh/ohmyzsh/blob/master")
        + extract_shell_repo("ohmyzsh", "plugins/**/*.zsh", "https://github.com/ohmyzsh/ohmyzsh/blob/master")
        + extract_shell_repo("nvm", "*.sh", "https://github.com/nvm-sh/nvm/blob/master")
        + extract_shell_repo("sdkman", "**/*.sh", "https://github.com/sdkman/sdkman-cli/blob/master")
        + extract_md_repo("dotfiles", "README.md", "https://github.com/mathiasbynens/dotfiles/blob/main/README.md")
        + extract_shell_repo("dotfiles", ".*", "https://github.com/mathiasbynens/dotfiles/blob/main")
        + extract_shell_repo("hardening", "scripts/*", "https://github.com/konstruktoid/hardening/blob/master")
        + extract_shell_repo("peass-ng", "linPEAS/builder/linpeas_parts/**/*.sh", "https://github.com/peass-ng/PEASS-ng/blob/master")
    )

if __name__ == "__main__":
    all_rows = extract_part4_all()
    from collections import Counter
    print("Part 4 total:", len(all_rows))
    print("By subcat:", Counter(r["subcat"] for r in all_rows))
    print("By source x subcat:", Counter((r["source_type"], r["subcat"]) for r in all_rows))
