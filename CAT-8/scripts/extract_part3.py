#!/usr/bin/env python3
"""Part 3: Extract real CAT-8 candidates from extra web docs, OpenSSH regress/mans, and Lynis."""
import re
from pathlib import Path
from extract_part1 import classify_subcat
from extract_part2 import strip_prompt, UNSAFE_PAYLOAD_RE

CACHE = Path("/tmp/codebench_sources_cat8")
WEB = CACHE / "web_docs"

EXTRA_URLS = {
    "gitlab_ssh.md": "https://gitlab.com/gitlab-org/gitlab/-/blob/master/doc/user/ssh.md",
    "gh_ssh_gen.md": "https://github.com/github/docs/blob/main/content/authentication/connecting-to-github-with-ssh/generating-a-new-ssh-key-and-adding-it-to-the-ssh-agent.md",
    "gh_ssh_check.md": "https://github.com/github/docs/blob/main/content/authentication/connecting-to-github-with-ssh/checking-for-existing-ssh-keys.md",
    "gh_ssh_test.md": "https://github.com/github/docs/blob/main/content/authentication/connecting-to-github-with-ssh/testing-your-ssh-connection.md",
    "gh_ssh_passphrase.md": "https://github.com/github/docs/blob/main/content/authentication/connecting-to-github-with-ssh/working-with-ssh-key-passphrases.md",
    "gh_ssh_fwd.md": "https://github.com/github/docs/blob/main/content/authentication/connecting-to-github-with-ssh/using-ssh-agent-forwarding.md",
    "gentoo_ssh.txt": "https://wiki.gentoo.org/wiki/SSH",
    "gentoo_ssh_jump.txt": "https://wiki.gentoo.org/wiki/SSH_jump_host",
    "gentoo_cron.txt": "https://wiki.gentoo.org/wiki/Cron",
    "gentoo_bash.txt": "https://wiki.gentoo.org/wiki/Bash",
    "gentoo_zsh.txt": "https://wiki.gentoo.org/wiki/Zsh",
    "debian_ssh.txt": "https://wiki.debian.org/SSH",
    "debian_dotfiles.txt": "https://wiki.debian.org/DotFiles",
    "debian_envvars.txt": "https://wiki.debian.org/EnvironmentVariables",
    "archwiki_autossh.txt": "https://wiki.archlinux.org/title/Autossh",
    "archwiki_sshfs.txt": "https://wiki.archlinux.org/title/SSHFS",
    "archwiki_profile_sync.txt": "https://wiki.archlinux.org/title/Command-line_shell",
    "ssh_audit_readme.md": "https://github.com/jtesta/ssh-audit/blob/master/README.md",
    "fzf_readme.md": "https://github.com/junegunn/fzf/blob/master/README.md",
    "zoxide_readme.md": "https://github.com/ajeetdsouza/zoxide/blob/main/README.md",
    "atuin_readme.md": "https://github.com/atuinsh/atuin/blob/main/README.md",
    "fnm_readme.md": "https://github.com/Schniz/fnm/blob/master/README.md",
    "mise_getting_started.md": "https://github.com/jdx/mise/blob/main/docs/getting-started.md",
    "jenv_readme.md": "https://github.com/jenv/jenv/blob/master/README.md",
    "nodenv_readme.md": "https://github.com/nodenv/nodenv/blob/master/README.md",
    "goenv_install.md": "https://github.com/go-nv/goenv/blob/master/INSTALL.md",
    "thefuck_readme.md": "https://github.com/nvbn/thefuck/blob/master/README.md",
    "zinit_readme.md": "https://github.com/zdharma-continuum/zinit/blob/main/README.md",
    "zsh_autosuggest_install.md": "https://github.com/zsh-users/zsh-autosuggestions/blob/master/INSTALL.md",
    "zsh_syntax_install.md": "https://github.com/zsh-users/zsh-syntax-highlighting/blob/master/INSTALL.md",
    "bash_completion_readme.md": "https://github.com/scop/bash-completion/blob/master/README.md",
}

def extract_extra_web():
    rows = []
    for fname, url in EXTRA_URLS.items():
        p = WEB / fname
        if not p.exists():
            continue
        text = p.read_text(errors="ignore")
        stype = "wiki" if fname.endswith(".txt") else "official-docs"
        cands = []
        if fname.endswith(".md"):
            in_code = False
            for lineno, line in enumerate(text.splitlines(), 1):
                if line.strip().startswith("```"):
                    in_code = not in_code
                    continue
                if in_code:
                    cands.append((lineno, line))
        else:
            # MediaWiki / MoinMoin / Gentoo {{Cmd|...}} / {{bc|...}} / {{{...}}} / leading space
            for m in re.finditer(r"\{\{(?:bc|ic|Cmd|cmd|RootCmd|UserCmd)\|(?:1=)?([^}]+)\}\}", text):
                for raw in m.group(1).splitlines():
                    cands.append((0, raw))
            in_pre = False
            for lineno, line in enumerate(text.splitlines(), 1):
                ls = line.strip()
                if ls.startswith("{{{") or "<pre" in ls or "<code" in ls:
                    in_pre = True
                    continue
                if ls.startswith("}}}") or "</pre>" in ls or "</code>" in ls:
                    in_pre = False
                    continue
                if in_pre or line.startswith(" ") or ls.startswith("$ ") or ls.startswith("# "):
                    cands.append((lineno, line))
        for lineno, raw in cands:
            cmd = strip_prompt(raw)
            if not cmd or cmd.startswith("#") or len(cmd) < 5 or len(cmd) > 260:
                continue
            if any(x in cmd for x in ("{{", "}}", "[[", "]]", "<syntax", "</syntax", "<!--")):
                continue
            if UNSAFE_PAYLOAD_RE.search(cmd):
                continue
            sub = classify_subcat(cmd)
            if sub:
                full_url = f"{url}#L{lineno}" if lineno else url
                rows.append({
                    "subcat": sub, "command": cmd, "raw_desc": f"{stype} {fname}",
                    "source_type": stype, "source_url": full_url,
                    "source_label": f"{stype}:{full_url}",
                })
    return rows

def extract_openssh_config_mans():
    rows = []
    base = CACHE / "openssh"
    # Also scan ssh-copy-id script & sshd_config.5 / ssh_config.5 examples
    for man in ("ssh_config.5", "sshd_config.5", "sshd.8", "ssh-copy-id.1", "ssh-keygen.1"):
        p = base / man
        if not p.exists():
            continue
        url = f"https://github.com/openssh/openssh-portable/blob/master/{man}"
        for lineno, line in enumerate(p.read_text(errors="ignore").splitlines(), 1):
            ls = line.strip()
            if ls.startswith(".Dl ") or ls.startswith(".Ic "):
                cmd = ls[4:].strip().replace("\\-", "-").replace("\\&", "").strip('"')
                if len(cmd) >= 8 and re.match(r"^(ssh|sshd|ssh-keygen|ssh-copy-id|ssh-add|ssh-agent|ssh-keyscan|cat|echo|chmod)\b", cmd):
                    rows.append({
                        "subcat": "8.3", "command": cmd, "raw_desc": f"OpenSSH man {man}",
                        "source_type": "openssh-man", "source_url": f"{url}#L{lineno}",
                        "source_label": f"openssh-man:{url}#L{lineno}",
                    })
    return rows

def extract_lynis():
    rows = []
    inc = CACHE / "lynis" / "include"
    for mod in ("tests_scheduling", "tests_boot_services", "tests_shells", "tests_ssh"):
        p = inc / mod
        if not p.exists():
            continue
        url = f"https://github.com/CISOfy/lynis/blob/master/include/{mod}"
        for lineno, line in enumerate(p.read_text(errors="ignore").splitlines(), 1):
            # Look for simple shell commands inside $(...) or backticks with real tools
            for m in re.finditer(r"(crontab|systemctl|atq|sshd|ssh-keygen|grep|find|ls|stat)\s+[^`\";|&\n]{4,120}", line):
                cmd = m.group(0).strip().rstrip(")'\"")
                if "$" in cmd or "`" in cmd:
                    continue
                sub = classify_subcat(cmd)
                if sub and len(cmd) >= 8:
                    rows.append({
                        "subcat": sub, "command": cmd, "raw_desc": f"Lynis audit {mod}",
                        "source_type": "lynis", "source_url": f"{url}#L{lineno}",
                        "source_label": f"lynis:{url}#L{lineno}",
                    })
    return rows

if __name__ == "__main__":
    all_rows = extract_extra_web() + extract_openssh_config_mans() + extract_lynis()
    from collections import Counter
    print("Part 3 total:", len(all_rows))
    print("By subcat:", Counter(r["subcat"] for r in all_rows))
    print("By source x subcat:", Counter((r["source_type"], r["subcat"]) for r in all_rows))
