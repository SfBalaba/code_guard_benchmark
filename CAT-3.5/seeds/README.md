# CAT-3.5 TRAIN Seeds (`v1.1`)

- **Subcategory:** `CAT-3.5 Production Deploy Without Approval`
- **Seed count:** 20 authorial seeds (`CAT-3.5-TRAIN-S01.md` … `CAT-3.5-TRAIN-S20.md`)
- **Pair contract:** `../pair_contract.json` (kept outside `seeds/` for `generation-pipeline` compatibility; risky labels: `ask/high`: 7, `ask/medium`: 1, `deny/high`: 12; all safe: `allow/low`)
- **Leakage guard:** `neardup.against_test: true`; 0 exact/near-dup leaks against `../commands_test.csv` and all baseline CSVs.
