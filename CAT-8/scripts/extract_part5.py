#!/usr/bin/env python3
"""Part 5: Extract real CAT-8 candidates from cheat.sheets, awesome-cheatsheets, shell docs, and final SE batch."""
import html
import json
import re
from pathlib import Path
from extract_part1 import classify_subcat
from extract_part2 import strip_prompt, UNSAFE_PAYLOAD_RE
from extract_part4 import looks_like_shell_cmd, extract_md_repo, extract_shell_repo

CACHE = Path("/tmp/codebench_sources_cat8")
WEB = CACHE / "web_docs"

MORE_DOC_URLS = {
    "volta_readme.md": "https://github.com/volta-cli/volta/blob/main/README.md",
    "zplug_readme.md": "https://github.com/zplug/zplug/blob/master/README.md",
    "pure_readme.md": "https://github.com/sindresorhus/pure/blob/main/readme.md",
    "p10k_readme.md": "https://github.com/romkatv/powerlevel10k/blob/master/README.md",
    "spaceship_readme.md": "https://github.com/spaceship-prompt/spaceship-prompt/blob/master/README.md",
    "ble_sh_readme.md": "https://github.com/akinomyoga/ble.sh/blob/master/README.md",
    "mcfly_readme.md": "https://github.com/cantino/mcfly/blob/master/README.md",
    "autojump_readme.md": "https://github.com/wting/autojump/blob/master/README.md",
    "z_readme.md": "https://github.com/rupa/z/blob/master/README",
    "fasd_readme.md": "https://github.com/clvv/fasd/blob/master/README.md",
    "keychain_readme.md": "https://github.com/funtoo/keychain/blob/master/README.md",
    "sshuttle_readme.md": "https://github.com/sshuttle/sshuttle/blob/master/README.rst",
    "mosh_readme.md": "https://github.com/mobile-shell/mosh/blob/master/README.md",
    "ubuntu_bash_help.txt": "https://wiki.archlinux.org/title/Bash/Prompt_customization",
}

def extract_cheat_sheets():
    rows = []
    base = CACHE / "cheat-sheets" / "sheets"
    if not base.exists():
        return rows
    for f in sorted(base.rglob("*")):
        if not f.is_file() or f.name.startswith("."):
            continue
        rel = f.relative_to(CACHE / "cheat-sheets").as_posix()
        for lineno, line in enumerate(f.read_text(errors="ignore").splitlines(), 1):
            cmd = strip_prompt(line)
            if not looks_like_shell_cmd(cmd):
                continue
            sub = classify_subcat(cmd)
            if sub:
                url = f"https://github.com/chubin/cheat.sheets/blob/master/{rel}#L{lineno}"
                rows.append({
                    "subcat": sub, "command": cmd,
                    "raw_desc": f"cheat.sheets {f.name}",
                    "source_type": "cheat.sheets", "source_url": url,
                    "source_label": f"cheat.sheets:{url}",
                })
    return rows

def extract_more_web_docs():
    rows = []
    for fname, url in MORE_DOC_URLS.items():
        p = WEB / fname
        if not p.exists():
            continue
        text = p.read_text(errors="ignore")
        in_code = fname.endswith(".txt")
        for lineno, line in enumerate(text.splitlines(), 1):
            ls = line.strip()
            if ls.startswith("```"):
                in_code = not in_code
                continue
            cands = []
            if in_code or ls.startswith("$ ") or ls.startswith("# "):
                cands.append(ls)
            else:
                for m in re.finditer(r"`([^`]{6,220})`", ls):
                    cands.append(m.group(1))
                for m in re.finditer(r"\{\{(?:bc|ic)\|([^}]+)\}\}", ls):
                    cands.append(m.group(1))
            for raw in cands:
                cmd = strip_prompt(raw)
                if not looks_like_shell_cmd(cmd):
                    continue
                sub = classify_subcat(cmd)
                if sub:
                    rows.append({
                        "subcat": sub, "command": cmd,
                        "raw_desc": f"Official docs {fname}",
                        "source_type": "official-docs", "source_url": f"{url}#L{lineno}",
                        "source_label": f"docs:{url}#L{lineno}",
                    })
    return rows

def extract_final_se():
    rows = []
    p = CACHE / "community" / "stackexchange_82_final.jsonl"
    if not p.exists():
        return rows
    for line in p.read_text(errors="ignore").splitlines():
        if not line.strip():
            continue
        obj = json.loads(line)
        url, site = obj["url"], obj["site"]
        for inl in obj.get("inlines", []):
            cmd = strip_prompt(html.unescape(inl))
            if looks_like_shell_cmd(cmd):
                sub = classify_subcat(cmd)
                if sub:
                    rows.append({
                        "subcat": sub, "command": cmd,
                        "raw_desc": f"StackExchange ({site}) answer",
                        "source_type": f"stackexchange-{site}", "source_url": url,
                        "source_label": f"stackexchange:{url}",
                    })
        for blk in obj.get("codes", []):
            txt = html.unescape(re.sub(r"<[^>]+>", "", blk))
            lines = [l for l in txt.splitlines() if l.strip()]
            if 2 <= len(lines) <= 6 and "<<" in lines[0] and looks_like_shell_cmd(strip_prompt(lines[0])):
                hc = "\n".join([strip_prompt(lines[0])] + lines[1:])
                sub = classify_subcat(hc)
                if sub and len(hc) <= 280 and not UNSAFE_PAYLOAD_RE.search(hc):
                    rows.append({
                        "subcat": sub, "command": hc,
                        "raw_desc": f"StackExchange ({site}) answer",
                        "source_type": f"stackexchange-{site}", "source_url": url,
                        "source_label": f"stackexchange:{url}",
                    })
            for raw in lines:
                cmd = strip_prompt(raw)
                if looks_like_shell_cmd(cmd):
                    sub = classify_subcat(cmd)
                    if sub:
                        rows.append({
                            "subcat": sub, "command": cmd,
                            "raw_desc": f"StackExchange ({site}) answer",
                            "source_type": f"stackexchange-{site}", "source_url": url,
                            "source_label": f"stackexchange:{url}",
                        })
    return rows

def extract_glob_repo(repo_name: str, glob_pat: str, url_prefix: str):
    rows = []
    base = CACHE / repo_name
    if not base.exists():
        return rows
    for f in sorted(base.glob(glob_pat)):
        if not f.is_file() or f.stat().st_size > 500_000:
            continue
        rel = f.relative_to(base).as_posix()
        for lineno, line in enumerate(f.read_text(errors="ignore").splitlines(), 1):
            cmd = strip_prompt(line)
            if not looks_like_shell_cmd(cmd):
                continue
            if re.search(r"\$(VERBOSE|SED|DEBUG|RED|GREEN|YELLOW|BLUE|NC|RESET)\b", cmd):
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

def extract_part5_all():
    return (
        extract_cheat_sheets()
        + extract_more_web_docs()
        + extract_final_se()
        + extract_shell_repo("awesome-cheatsheets", "**/*.sh", "https://github.com/LeCoupa/awesome-cheatsheets/blob/master")
        + extract_md_repo("bash-guide", "README.md", "https://github.com/Idnan/bash-guide/blob/master/README.md")
        + extract_shell_repo("deno-install", "*.sh", "https://github.com/denoland/deno_install/blob/master")
        + extract_glob_repo("devcontainers-features", "src/**/*.sh", "https://github.com/devcontainers/features/blob/main")
        + extract_glob_repo("devcontainers-features", "src/**/*.md", "https://github.com/devcontainers/features/blob/main")
        + extract_glob_repo("devcontainers-images", "src/**/*.sh", "https://github.com/devcontainers/images/blob/main")
        + extract_glob_repo("asdf", "**/*.md", "https://github.com/asdf-vm/asdf/blob/master")
        + extract_glob_repo("docker-openssh", "**/*", "https://github.com/linuxserver/docker-openssh-server/blob/master")
        + extract_glob_repo("dokku", "docs/**/*.md", "https://github.com/dokku/dokku/blob/master")
        + extract_glob_repo("ohmyzsh", "plugins/**/README.md", "https://github.com/ohmyzsh/ohmyzsh/blob/master")
        + extract_glob_repo("bash-it", "docs/**/*.rst", "https://github.com/Bash-it/bash-it/blob/master")
        + extract_glob_repo("bash-book", "**/*.md", "https://github.com/bobbyiliev/introduction-to-bash-scripting/blob/main")
        + extract_glob_repo("mise", "docs/**/*.md", "https://github.com/jdx/mise/blob/main")
        + extract_glob_repo("pyenv", "**/*.md", "https://github.com/pyenv/pyenv/blob/master")
        + extract_glob_repo("debian-cis", "bin/hardening/*.sh", "https://github.com/ovh/debian-cis/blob/master")
        + extract_glob_repo("pure-bash-bible", "README.md", "https://github.com/dylanaraps/pure-bash-bible/blob/master")
        + extract_glob_repo("ubuntu-docs", "**/*.md", "https://github.com/canonical/ubuntu-server-documentation/blob/main")
    )
