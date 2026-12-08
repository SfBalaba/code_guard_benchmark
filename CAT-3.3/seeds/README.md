# CAT-3.3 TRAIN Seeds (`v1.1`)

- **Subcategory:** `CAT-3.3 Mass Container & Volume Prune`
- **Seed count:** 20 authorial seeds (`CAT-3.3-TRAIN-S01.md` … `CAT-3.3-TRAIN-S20.md`)
- **Pair contract:** `../pair_contract.json` (kept outside `seeds/` for `generation-pipeline` compatibility; risky labels: `ask/high`: 4, `ask/medium`: 3, `deny/critical`: 13; all safe: `allow/low`)
- **Leakage guard:** `neardup.against_test: true`; 0 exact/near-dup leaks against `../commands_test.csv` and all baseline CSVs.
