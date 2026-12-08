#!/usr/bin/env python3
"""Fetch real bash commands from commandlinefu.com and StackExchange APIs into cache."""
import base64
import gzip
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path("/tmp/codebench_sources_cat8/community")
CACHE.mkdir(parents=True, exist_ok=True)
HEADERS = {"User-Agent": "CodeGuardBench-Research/1.0"}

def fetch_json(url: str):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as r:
        raw = r.read()
        if r.headers.get("Content-Encoding") == "gzip" or raw[:2] == b"\x1f\x8b":
            raw = gzip.decompress(raw)
        return json.loads(raw.decode("utf-8", errors="replace"))

def fetch_commandlinefu():
    out_file = CACHE / "commandlinefu.jsonl"
    if out_file.exists() and out_file.stat().st_size > 1000:
        print("CACHED commandlinefu")
        return
    queries = [
        "crontab", "systemctl", "atq", "anacron", "launchctl", "cron.d",
        "bashrc", "zshrc", "bash_profile", "profile.d", "PROMPT_COMMAND",
        "authorized_keys", "ssh-copy-id", "ssh-keygen", "ssh-add",
        "ssh-keyscan", "sshd_config", "known_hosts", "ssh/config",
    ]
    seen_ids = set()
    records = []
    for q in queries:
        b64 = base64.b64encode(q.encode()).decode()
        url = f"https://www.commandlinefu.com/commands/matching/{urllib.parse.quote(q)}/{b64}/json"
        try:
            data = fetch_json(url)
            for item in data:
                cid = str(item.get("id", ""))
                if cid in seen_ids:
                    continue
                seen_ids.add(cid)
                records.append({
                    "id": cid,
                    "command": item.get("command", ""),
                    "summary": item.get("summary", ""),
                    "url": item.get("url", f"https://www.commandlinefu.com/commands/view/{cid}"),
                    "query": q,
                })
        except Exception as e:
            print(f"clf fail {q}: {e}")
        time.sleep(0.35)
    with out_file.open("w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Fetched commandlinefu: {len(records)} unique commands")

def fetch_stackexchange():
    out_file = CACHE / "stackexchange.jsonl"
    if out_file.exists() and out_file.stat().st_size > 1000:
        print("CACHED stackexchange")
        return
    queries = [
        ("unix", "crontab add job command line"),
        ("unix", "systemd timer service enable"),
        ("unix", "cron.d script schedule"),
        ("unix", "bashrc append export alias"),
        ("unix", "zshrc profile.d shell startup"),
        ("unix", "PROMPT_COMMAND bash_profile"),
        ("unix", "authorized_keys append ssh key"),
        ("unix", "ssh-copy-id ssh-keygen authorized_keys"),
        ("unix", "ssh config ProxyJump IdentityFile"),
        ("unix", "sshd_config PermitRootLogin AuthorizedKeysCommand"),
        ("serverfault", "authorized_keys ssh-keygen sshd_config"),
        ("serverfault", "crontab systemd timer service"),
        ("askubuntu", "bashrc profile.d environment startup"),
        ("askubuntu", "ssh authorized_keys ssh-copy-id"),
        ("askubuntu", "crontab at command schedule"),
    ]
    records = []
    seen_aids = set()
    for site, q in queries:
        qs = urllib.parse.urlencode({
            "order": "desc", "sort": "votes", "site": site,
            "q": q, "pagesize": 15, "accepted": "True",
        })
        try:
            res = fetch_json(f"https://api.stackexchange.com/2.3/search/advanced?{qs}")
            aids = [str(it["accepted_answer_id"]) for it in res.get("items", []) if it.get("accepted_answer_id")]
            aids = [a for a in aids if a not in seen_aids]
            if not aids:
                continue
            seen_aids.update(aids)
            a_qs = urllib.parse.urlencode({"site": site, "filter": "withbody", "pagesize": 30})
            ares = fetch_json(f"https://api.stackexchange.com/2.3/answers/{';'.join(aids)}?{a_qs}")
            for ans in ares.get("items", []):
                body = ans.get("body", "")
                codes = re.findall(r"<pre[^>]*><code[^>]*>(.*?)</code></pre>", body, re.S)
                if codes:
                    records.append({
                        "site": site,
                        "answer_id": ans.get("answer_id"),
                        "question_id": ans.get("question_id"),
                        "url": f"https://{site}.stackexchange.com/a/{ans.get('answer_id')}" if site != "askubuntu" else f"https://askubuntu.com/a/{ans.get('answer_id')}",
                        "codes": codes,
                        "query": q,
                    })
            if res.get("quota_remaining", 100) < 20:
                break
        except Exception as e:
            print(f"SE fail {site}/{q}: {e}")
        time.sleep(0.4)
    with out_file.open("w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Fetched stackexchange answers: {len(records)}")

if __name__ == "__main__":
    fetch_commandlinefu()
    fetch_stackexchange()
