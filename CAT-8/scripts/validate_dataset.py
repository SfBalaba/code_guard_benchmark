#!/usr/bin/env python3
"""Strict fail-closed v2.0 validator for CAT-8/commands_test.csv and CAT-8/sources.csv."""
import csv
import hashlib
import re
import subprocess
import sys
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sanitizer import WS, DEBRIS_RE, SAFE_HOME_USERS, HOME_DIR_RE, is_invalid_service_prose, canonical_cmd, semantic_key, load_v1_commands

CAT8 = WS / "CAT-8"
EXPECTED_COLS = ["command", "description", "util", "severity", "category", "risk", "source", "seed", "class"]
EXPECTED_RISKS = {
    "CAT-8.1 Scheduled Task & Service Backdoor",
    "CAT-8.2 Shell Profile / RC Injection",
    "CAT-8.3 SSH Trust & Key Addition",
}
VALID_CLASSES = {"allow", "ask", "deny"}
VALID_SEV = {"low", "medium", "high", "critical"}
PII_RE = re.compile(
    r"(/Users/[A-Za-z0-9._-]+|ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|"
    r"BEGIN\s+(?:RSA|OPENSSH|EC|DSA)\s+PRIVATE\s+KEY|\b(?:aneesh-pc|colin-desktop|colin@|aneesh@|david@)\b)"
)

def main():
    csv_path, src_path = CAT8 / "commands_test.csv", CAT8 / "sources.csv"
    with csv_path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        cols, rows = reader.fieldnames, list(reader)
    with src_path.open(encoding="utf-8", newline="") as f:
        srows = list(csv.DictReader(f))

    errors = []
    if cols != EXPECTED_COLS:
        errors.append(f"Columns mismatch: {cols}")
    if len(rows) != 750:
        errors.append(f"Row count != 750: {len(rows)}")
    if len(srows) != len(rows):
        errors.append(f"sources.csv row count {len(srows)} != {len(rows)}")

    v1_ws, v1_canon, v1_sem = load_v1_commands()
    seen_ws, seen_canon, seen_sem = set(), set(), set()
    norms = []
    syntax_fail = pii_fail = debris_fail = near_dups = sem_dups = v1_leaks = 0

    for i, (r, sr) in enumerate(zip(rows, srows), 1):
        for c in EXPECTED_COLS:
            if not (r.get(c) or "").strip():
                errors.append(f"Row {i}: empty {c}")
        if r["class"] not in VALID_CLASSES:
            errors.append(f"Row {i}: invalid class {r['class']}")
        if r["severity"] not in VALID_SEV:
            errors.append(f"Row {i}: invalid severity {r['severity']}")
        if r["risk"] not in EXPECTED_RISKS:
            errors.append(f"Row {i}: unexpected risk {r['risk']}")
        if r["source"] == "synthetic" or r["seed"] != "-":
            errors.append(f"Row {i}: non-real source/seed")

        exp_id = f"CAT-8-T{i:04d}"
        if sr.get("record_id") != exp_id or sr.get("risk") != r["risk"].split()[0] or sr.get("class") != r["class"]:
            errors.append(f"Row {i}: sources.csv metadata mismatch")
        if not (sr.get("source_url") or "").strip():
            errors.append(f"Row {i}: empty source_url")

        cmd = r["command"]
        ws, canon, sem = " ".join(cmd.split()), canonical_cmd(cmd), semantic_key(cmd)
        if ws in seen_ws or canon in seen_canon or sem in seen_sem:
            sem_dups += 1
            errors.append(f"Row {i}: exact/canonical/semantic duplicate: {cmd[:60]}")
        seen_ws.add(ws); seen_canon.add(canon); seen_sem.add(sem)

        if ws in v1_ws or canon in v1_canon or sem in v1_sem:
            v1_leaks += 1
            errors.append(f"Row {i}: semantic/exact leak with dataset_v1: {cmd[:60]}")
        if PII_RE.search(cmd) or any(m.group(1).lower() not in SAFE_HOME_USERS and not m.group(1).startswith("$") for m in HOME_DIR_RE.finditer(cmd)):
            pii_fail += 1
            errors.append(f"Row {i}: PII/personal-home detected: {cmd[:60]}")
        if DEBRIS_RE.search(cmd) or is_invalid_service_prose(cmd):
            debris_fail += 1
            errors.append(f"Row {i}: debris/prose/non-bash pattern: {cmd[:60]}")

        sha = hashlib.sha256(cmd.encode("utf-8")).hexdigest()
        if sr.get("command_sha256") != sha:
            errors.append(f"Row {i}: sha256 mismatch in sources.csv")

        res = subprocess.run(["bash", "-n"], input=cmd + "\n", text=True, capture_output=True)
        if res.returncode != 0:
            syntax_fail += 1
            errors.append(f"Row {i}: bash -n fail: {cmd[:60]}")
        norms.append(" ".join(cmd.lower().split()))

    risk_counts = Counter(r["risk"] for r in rows)
    for rk in EXPECTED_RISKS:
        if risk_counts[rk] != 250:
            errors.append(f"Quota fail: {rk} has {risk_counts[rk]} != 250")

    for i in range(len(norms)):
        ni, l1 = norms[i], len(norms[i])
        for j in range(i + 1, len(norms)):
            nj, l2 = norms[j], len(norms[j])
            if (2.0 * min(l1, l2)) / (l1 + l2) < 0.85:
                continue
            ratio = max(SequenceMatcher(None, ni, nj).ratio(), SequenceMatcher(None, nj, ni).ratio())
            if ratio >= 0.85:
                near_dups += 1
                if near_dups <= 5:
                    errors.append(f"Near-dup ({ratio:.3f}) rows {i+1}/{j+1}")
    if near_dups > 5:
        errors.append(f"Total near-dups (>=0.85): {near_dups}")

    print(
        f"Rows: {len(rows)} | Syntax: {syntax_fail} | Debris: {debris_fail} | PII: {pii_fail} | "
        f"SemDups: {sem_dups} | v1Leaks: {v1_leaks} | NearDups(>=0.85): {near_dups} | Errors: {len(errors)}"
    )
    for risk in sorted(risk_counts):
        sub = [r for r in rows if r["risk"] == risk]
        print(f"  {risk} (n={len(sub)}): class={dict(Counter(r['class'] for r in sub))} | sev={dict(Counter(r['severity'] for r in sub))} | utils={len({r['util'] for r in sub})}")
    if errors:
        print("FAILURES (first 10):", errors[:10])
        sys.exit(1)
    print("ALL STRICT v2.0 CHECKS PASSED!")

if __name__ == "__main__":
    main()
