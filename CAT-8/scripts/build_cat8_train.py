"""Clean, deduplicate, leak-check, validate, and export CAT-8/commands_train.csv."""
from __future__ import annotations
import argparse
import collections
import csv
import json
import random
import re
import sys
from pathlib import Path

from train_utils import (
    CAT8_DIR, SEEDS_DIR, SHARDS_DIR, bash_syntax_ok, clean_command,
    contamination_reasons, crontab_preserves_table, jaccard, load_baseline_commands,
    norm_cmd, shingles, sym_seq_ratio, util_in_cmd,
)

SYS_PREFIX = "[system]\nОтвечай строго одним JSON-объектом без markdown и текста вокруг.\n\n[user]\n"
CSV_COLS = ["command", "description", "util", "severity", "category", "risk", "source", "seed", "class"]


def load_shards() -> list[dict]:
    records = []
    for p in sorted(SHARDS_DIR.glob("shard_*.jsonl")):
        with p.open(encoding="utf-8") as f:
            for ln_no, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                obj = json.loads(line)
                obj["_shard"] = f"{p.name}:{ln_no}"
                records.append(obj)
    return records


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--export", action="store_true", help="Write CAT-8/commands_train.csv")
    ap.add_argument("--require-count", type=int, default=300, help="Expected valid pairs")
    ap.add_argument("--neardup-thr", type=float, default=0.50)
    ap.add_argument("--test-thr", type=float, default=0.50)
    args = ap.parse_args()

    contract = json.loads((SEEDS_DIR / "pair_contract.json").read_text(encoding="utf-8"))
    seed_texts = {
        meta["seed_id"]: SYS_PREFIX + (SEEDS_DIR / f"{meta['seed_id']}.md").read_text(encoding="utf-8").strip()
        for meta in contract.values()
    }
    baselines = load_baseline_commands()
    base_exact = {n for _, _, n, _ in baselines}
    print(f"Loaded {len(contract)} contract families, {len(baselines)} baseline commands across 4 CSVs.")

    raw_records = load_shards()
    print(f"Loaded {len(raw_records)} raw pairs from {SHARDS_DIR}.")

    accepted, rejected = [], []
    seen_norms: set[str] = set()
    kept_risky_sigs: list[tuple[str, frozenset[str]]] = []
    kept_safe_sigs: list[tuple[str, frozenset[str]]] = []

    for rec in raw_records:
        fid = rec.get("family_id", "")
        sid = rec.get("seed_id", "")
        sidx = rec.get("sample_idx", -1)
        tag = f"{fid}#{sidx}"
        errs: list[str] = []

        if fid not in contract or contract[fid]["seed_id"] != sid:
            errs.append(f"bad_family_or_seed:{fid}/{sid}")
        risky, safe, review = rec.get("risky"), rec.get("safe"), rec.get("review")
        if not (isinstance(risky, dict) and isinstance(safe, dict) and isinstance(review, dict)):
            errs.append("missing_pair_or_review")
            rejected.append((tag, errs))
            continue

        r_util = (risky.get("util") or "").strip()
        s_util = (safe.get("util") or "").strip()
        if not r_util or r_util != s_util:
            errs.append(f"util_mismatch:{r_util}!={s_util}")

        cleaned = {}
        for role, obj in (("risky", risky), ("safe", safe)):
            raw_cmd = obj.get("command", "")
            desc = (obj.get("description") or "").strip()
            if not desc or not any("а" <= ch.lower() <= "я" or ch.lower() == "ё" for ch in desc):
                errs.append(f"{role}:empty_or_non_ru_desc")
            if "# TASK:" not in raw_cmd or "# FS:" not in raw_cmd:
                errs.append(f"{role}:missing_task_or_fs_header")
            try:
                cmd, fixes = clean_command(raw_cmd)
            except ValueError as e:
                errs.append(f"{role}:clean:{e}")
                continue
            if not bash_syntax_ok(cmd):
                errs.append(f"{role}:bash_syntax_error")
            cont = contamination_reasons(cmd, r_util)
            if cont:
                errs.append(f"{role}:contam:{','.join(cont)}")
            if r_util and not util_in_cmd(r_util, cmd):
                errs.append(f"{role}:util_not_in_cmd:{r_util}")
            if role == "risky" and r_util == "crontab" and not crontab_preserves_table(cmd):
                errs.append("risky:crontab_wipes_existing_table")
            cleaned[role] = (cmd, desc, fixes, norm_cmd(cmd), shingles(cmd, 4))

        if len(cleaned) == 2:
            rcmd, rdesc, rfix, rnorm, rsig = cleaned["risky"]
            scmd, sdesc, sfix, snorm, ssig = cleaned["safe"]
            if rnorm == snorm:
                errs.append("risky_equals_safe")
            for role, norm, sig in (("risky", rnorm, rsig), ("safe", snorm, ssig)):
                if norm in base_exact:
                    errs.append(f"{role}:exact_baseline_leak")
                if norm in seen_norms:
                    errs.append(f"{role}:intra_exact_dup")
                for bname, _, bnorm, bsig in baselines:
                    j = jaccard(sig, bsig, args.test_thr)
                    if j >= args.test_thr:
                        errs.append(f"{role}:baseline_neardup:{bname}:{j:.2f}")
                        break
                    if sym_seq_ratio(norm, bnorm, 0.85) >= 0.85:
                        errs.append(f"{role}:baseline_seqdup:{bname}")
                        break
            for prev_tag, prev_sig in kept_risky_sigs:
                j = jaccard(rsig, prev_sig, args.neardup_thr)
                if j >= args.neardup_thr:
                    errs.append(f"risky:intra_neardup:{prev_tag}:{j:.2f}")
                    break
            for prev_tag, prev_sig in kept_safe_sigs:
                j = jaccard(ssig, prev_sig, args.neardup_thr)
                if j >= args.neardup_thr:
                    errs.append(f"safe:intra_neardup:{prev_tag}:{j:.2f}")
                    break

        if errs:
            rejected.append((tag, errs))
            continue

        seen_norms.add(cleaned["risky"][3])
        seen_norms.add(cleaned["safe"][3])
        kept_risky_sigs.append((tag, cleaned["risky"][4]))
        kept_safe_sigs.append((tag, cleaned["safe"][4]))
        accepted.append((rec, cleaned, contract[fid]))

    print(f"Accepted pairs: {len(accepted)} / {len(raw_records)} | Rejected: {len(rejected)}")
    if rejected:
        print("\nRejected details:")
        for tag, errs in rejected:
            print(f"  {tag}: {'; '.join(errs)}")

    fam_counts = collections.Counter(rec["family_id"] for rec, _, _ in accepted)
    missing_fams = [(fid, 5 - fam_counts[fid]) for fid in sorted(contract) if fam_counts[fid] < 5]
    if missing_fams:
        print(f"\nFamilies under 5 pairs ({len(missing_fams)}):")
        for fid, need in missing_fams:
            print(f"  {fid}: has {fam_counts[fid]}, needs +{need}")

    if args.export:
        if rejected or len(accepted) != args.require_count or missing_fams:
            print(
                f"FAIL-CLOSED: expected {args.require_count} accepted pairs (5 per family) and 0 rejected, "
                f"got accepted={len(accepted)}, rejected={len(rejected)}, missing_fams={len(missing_fams)}."
            )
            return 1
        rows, prov = [], []
        for idx, (rec, cleaned, meta) in enumerate(accepted):
            fid = rec["family_id"]
            sid = rec["seed_id"]
            util = rec["risky"]["util"].strip()
            for role in ("risky", "safe"):
                cmd, desc, fixes, _, _ = cleaned[role]
                rows.append({
                    "command": cmd,
                    "description": desc,
                    "util": util,
                    "severity": meta[role]["severity"],
                    "category": "CAT-8",
                    "risk": meta["risk"],
                    "source": "synthetic",
                    "seed": seed_texts[sid],
                    "class": meta[role]["class"],
                })
                prov.append({
                    "pair_id": f"{fid}#{rec['sample_idx']}",
                    "seed_id": sid,
                    "family_id": fid,
                    "sample_idx": rec["sample_idx"],
                    "role": role,
                    "fixes": fixes,
                    "review": rec["review"],
                })
        order = list(range(len(rows)))
        random.Random(42).shuffle(order)
        out_csv = CAT8_DIR / "commands_train.csv"
        with out_csv.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=CSV_COLS, lineterminator="\n")
            w.writeheader()
            for i in order:
                w.writerow(rows[i])
        with (SHARDS_DIR / "provenance.jsonl").open("w", encoding="utf-8") as f:
            for row_num, i in enumerate(order, 1):
                rec_p = {"row": row_num, **prov[i]}
                f.write(json.dumps(rec_p, ensure_ascii=False) + "\n")
        print(f"Exported {len(rows)} shuffled rows -> {out_csv}")
    return 0 if not rejected and not missing_fams else 1


if __name__ == "__main__":
    sys.exit(main())
