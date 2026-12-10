"""Freeze inputs for a read-only, offline CAT-2 leakage audit."""
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent

def load(p):
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]

def write_rows(p, rows):
    p.write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows))

def main():
    manifest = []
    def snapshot(rel):
        src = BASE / rel
        dst = ROOT / 'snapshots/local' / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        manifest.append(dict(source=rel, snapshot=str(dst.relative_to(ROOT)),
                             sha256=hashlib.sha256(dst.read_bytes()).hexdigest()))
        return dst

    train, protected = [], []
    for prefix in ['base', 'new']:
        for split in ['train', 'development', 'holdout']:
            rel = f'iteration5_20261203/data/{prefix}_{split}.jsonl'
            for row in load(snapshot(rel)):
                row['audit_source'] = rel
                row['audit_split'] = split
                (train if split == 'train' else protected).append(row)
    exported = load(snapshot('iteration5_20261203/exports/augmented_train.jsonl'))
    assert exported == [{'command':r['command'], 'class':r['class']} for r in train]
    write_rows(ROOT/'inputs/local_train.jsonl', train)
    write_rows(ROOT/'inputs/protected_splits.jsonl', protected)
    external = load(ROOT/'inputs/remote_tests.jsonl')
    for rel in ['classifier_eval_20261201/data/test_records.jsonl',
                'iteration4_20261202/evaluation_only/source_boundary_probes.jsonl']:
        for i, row in enumerate(load(snapshot(rel)), 1):
            external.append(dict(id=f'local:{rel}:{i}', command=row['command'],
                                 path=rel, row=i, ref='historical_evaluation'))
    # No evaluation labels are exposed to the audit matcher.
    write_rows(ROOT/'inputs/external_tests.jsonl', external)
    for rel in ['iteration5_20261203/source/masker.py',
                'iteration5_20261203/source/guardrails_base.py',
                'iteration5_20261203/source/families.py',
                'iteration5_20261203/source/alias_firewall.py']:
        snapshot(rel)
    (ROOT/'local_manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(json.dumps(dict(train=len(train), protected=len(protected), external=len(external))))

if __name__ == '__main__':
    main()
