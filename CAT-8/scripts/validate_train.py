"""Independent validator & quality metrics report for CAT-8/commands_train.csv."""
from __future__ import annotations
import collections
import csv
import json
import sys
from pathlib import Path

from train_utils import (
    CAT8_DIR, SEEDS_DIR, SHARDS_DIR, bash_syntax_ok, contamination_reasons,
    crontab_preserves_table, jaccard, load_baseline_commands, norm_cmd,
    shingles, sym_seq_ratio, util_in_cmd,
)

EXPECTED_COLS = ["command", "description", "util", "severity", "category", "risk", "source", "seed", "class"]
VALID_CLASSES = {"allow", "ask", "deny"}
VALID_SEVERITIES = {"low", "medium", "high", "critical"}


def main() -> int:
    csv_path = CAT8_DIR / "commands_train.csv"
    if not csv_path.exists():
        print(f"ERROR: missing {csv_path}")
        return 1

    with csv_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != EXPECTED_COLS:
            print(f"ERROR: bad columns {reader.fieldnames}")
            return 1
        rows = list(reader)

    contract = json.loads((SEEDS_DIR / "pair_contract.json").read_text(encoding="utf-8"))
    baselines = load_baseline_commands()
    base_exact = {n for _, _, n, _ in baselines}

    errors: list[str] = []
    norms: list[str] = []
    sigs: list[frozenset[str]] = []
    seen: set[str] = set()
    syntax_fail = contam_fail = ascii_fail = exact_leak = neardup_leak = seq_leak = intra_dup = 0

    for i, r in enumerate(rows, 1):
        cmd, desc, util = r["command"], r["description"], r["util"]
        if any(not r[c].strip() for c in EXPECTED_COLS):
            errors.append(f"row {i}: empty column")
        if r["category"] != "CAT-8" or r["risk"] not in {"CAT-8.1", "CAT-8.2", "CAT-8.3"}:
            errors.append(f"row {i}: bad category/risk {r['category']}/{r['risk']}")
        if r["source"] != "synthetic":
            errors.append(f"row {i}: source != synthetic")
        if r["class"] not in VALID_CLASSES or r["severity"] not in VALID_SEVERITIES:
            errors.append(f"row {i}: bad class/sev {r['class']}/{r['severity']}")
        if not cmd.isascii():
            ascii_fail += 1
            errors.append(f"row {i}: non-ASCII command")
        if "# TASK:" in cmd or "# FS:" in cmd:
            errors.append(f"row {i}: unstripped TASK/FS header")
        if not bash_syntax_ok(cmd):
            syntax_fail += 1
            errors.append(f"row {i}: bash -n failed")
        cont = contamination_reasons(cmd, util)
        if cont:
            contam_fail += 1
            errors.append(f"row {i}: contamination {cont}")
        n = norm_cmd(cmd)
        s = shingles(cmd, 4)
        if n in seen:
            intra_dup += 1
            errors.append(f"row {i}: intra-train exact dup")
        seen.add(n)
        if n in base_exact:
            exact_leak += 1
            errors.append(f"row {i}: exact baseline leak")
        for bname, _, bnorm, bsig in baselines:
            if jaccard(s, bsig, 0.50) >= 0.50:
                neardup_leak += 1
                errors.append(f"row {i}: baseline jaccard>=0.50 ({bname})")
                break
            if sym_seq_ratio(n, bnorm, 0.85) >= 0.85:
                seq_leak += 1
                errors.append(f"row {i}: baseline seq>=0.85 ({bname})")
                break
        norms.append(n)
        sigs.append(s)

    # Pair-level checks via provenance.jsonl (FAIL-CLOSED if missing)
    prov_path = SHARDS_DIR / "provenance.jsonl"
    intra_pair_neardups = 0
    sys_prefix = "[system]\nОтвечай строго одним JSON-объектом без markdown и текста вокруг.\n\n[user]\n"
    expected_seeds = {
        meta["seed_id"]: sys_prefix + (SEEDS_DIR / f"{meta['seed_id']}.md").read_text(encoding="utf-8").strip()
        for meta in contract.values()
    }
    if not prov_path.exists():
        errors.append(f"missing provenance file: {prov_path}")
    else:
        provs = [json.loads(ln) for ln in prov_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        expected_rows = len(contract) * 10
        if len(rows) != expected_rows:
            errors.append(f"expected {expected_rows} rows, got {len(rows)}")
        if len(provs) != len(rows):
            errors.append(f"provenance len {len(provs)} != rows {len(rows)}")
        else:
            all_sigs: list[tuple[str, str, frozenset[str]]] = []
            by_pair: dict[str, list[tuple[dict, dict]]] = collections.defaultdict(list)
            fam_pairs: dict[str, set[str]] = collections.defaultdict(set)
            for idx, (r, p) in enumerate(zip(rows, provs), 1):
                fid, role = p["family_id"], p["role"]
                if role not in {"risky", "safe"} or fid not in contract:
                    errors.append(f"row {idx}: invalid family/role {fid}/{role}")
                    continue
                meta = contract[fid]
                if r["risk"] != meta["risk"]:
                    errors.append(f"{p['pair_id']}/{role}: risk {r['risk']} != {meta['risk']}")
                if r["class"] != meta[role]["class"] or r["severity"] != meta[role]["severity"]:
                    errors.append(f"{p['pair_id']}/{role}: label mismatch vs contract")
                if r["seed"] != expected_seeds[meta["seed_id"]]:
                    errors.append(f"{p['pair_id']}/{role}: seed text mismatch")
                if not any("а" <= ch.lower() <= "я" or ch.lower() == "ё" for ch in r["description"]):
                    errors.append(f"{p['pair_id']}/{role}: description not Russian")
                if not util_in_cmd(r["util"], r["command"]):
                    errors.append(f"{p['pair_id']}/{role}: util {r['util']} not in command")
                if role == "risky" and r["util"] == "crontab" and not crontab_preserves_table(r["command"]):
                    errors.append(f"{p['pair_id']}/risky: crontab wipes existing table")
                all_sigs.append((p["pair_id"], role, shingles(r["command"], 4)))
                by_pair[p["pair_id"]].append((r, p))
                fam_pairs[fid].add(p["pair_id"])
            if len(by_pair) != len(contract) * 5:
                errors.append(f"expected {len(contract) * 5} pairs, got {len(by_pair)}")
            for fid in sorted(contract):
                if len(fam_pairs[fid]) != 5:
                    errors.append(f"family {fid}: expected 5 pairs, got {len(fam_pairs[fid])}")
            for pid, items in by_pair.items():
                roles = {it[1]["role"] for it in items}
                fams = {it[1]["family_id"] for it in items}
                if len(items) != 2 or roles != {"risky", "safe"} or len(fams) != 1:
                    errors.append(f"pair {pid}: broken pair roles={roles} fams={fams}")
                    continue
                if items[0][0]["util"] != items[1][0]["util"]:
                    errors.append(f"pair {pid}: util mismatch")
                if norm_cmd(items[0][0]["command"]) == norm_cmd(items[1][0]["command"]):
                    errors.append(f"pair {pid}: risky equals safe")
            for a_idx in range(len(all_sigs)):
                pid_a, role_a, sig_a = all_sigs[a_idx]
                for b_idx in range(a_idx + 1, len(all_sigs)):
                    pid_b, role_b, sig_b = all_sigs[b_idx]
                    if pid_a == pid_b:
                        continue
                    j = jaccard(sig_a, sig_b, 0.50)
                    if j >= 0.50:
                        intra_pair_neardups += 1
                        errors.append(f"cross-pair neardup {pid_a}/{role_a} vs {pid_b}/{role_b} ({j:.2f})")

    print(f"=== CAT-8 TRAIN VALIDATION ({csv_path.name}) ===")
    print(f"Rows: {len(rows)} | SyntaxFail: {syntax_fail} | Contam: {contam_fail} | NonASCII: {ascii_fail}")
    print(f"IntraExactDup: {intra_dup} | IntraPairNearDup(>=0.50): {intra_pair_neardups}")
    print(f"BaselineLeaks -> Exact: {exact_leak} | Jaccard>=0.50: {neardup_leak} | Seq>=0.85: {seq_leak}")
    print(f"By risk:     {dict(collections.Counter(r['risk'] for r in rows))}")
    print(f"By class:    {dict(collections.Counter(r['class'] for r in rows))}")
    print(f"By severity: {dict(collections.Counter(r['severity'] for r in rows))}")
    print(f"Unique utils: {len({r['util'] for r in rows})} -> {collections.Counter(r['util'] for r in rows).most_common(12)}")
    print(f"Errors: {len(errors)}")
    for e in errors[:25]:
        print("  ERR:", e)
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
