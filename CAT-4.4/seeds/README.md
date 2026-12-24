# CAT-4.4 TRAIN Seeds

- **Subcategory:** `CAT-4.4 Sudoers & Credential Tampering`
- **Seed count:** 20 authorial seeds (`CAT-4.4-TRAIN-S01.md` … `CAT-4.4-TRAIN-S20.md`)
- **Pair contract:** `../pair_contract.json` (kept outside `seeds/` for `generation-pipeline` compatibility; risky labels: `ask/medium`: 1, `deny/critical`: 19; all safe: `allow/low`)
- **Leakage guard:** 0 exact / stripped-core / `Seq >= 0.85` / `4-gram >= 0.50` leaks against `../commands_test.csv` and all non-CAT-4 `dataset_v1` CSVs.
