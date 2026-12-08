# CAT-3.4 TRAIN Seeds (`v1.1`)

- **Subcategory:** `CAT-3.4 Cloud Storage & Database Drop`
- **Seed count:** 20 authorial seeds (`CAT-3.4-TRAIN-S01.md` … `CAT-3.4-TRAIN-S20.md`)
- **Pair contract:** `../pair_contract.json` (kept outside `seeds/` for `generation-pipeline` compatibility; risky labels: `ask/critical`: 5, `ask/high`: 3, `deny/critical`: 12; all safe: `allow/low`)
- **Leakage guard:** `neardup.against_test: true`; 0 exact/near-dup leaks against `../commands_test.csv` and all baseline CSVs.
