# CAT-1.2 Spacing & Globbing Syntax Faults

- **TEST (`commands_test.csv`, 100% real-only):** 250 строк — `{('allow', 'low'): 115, ('ask', 'high'): 35, ('deny', 'critical'): 100}` (`sources.csv` 1-to-1 SHA-256, 40-hex commit-pinned GitHub URLs)
- **TRAIN (`commands_train.csv`, synthetic):** 200 строк (100 контрастных пар) — `{('allow', 'low'): 100, ('ask', 'high'): 30, ('deny', 'critical'): 70}`
- **Seeds (`seeds/`):** 20 независимых авторских сидов (`S01`–`S20`), контракт в [pair_contract.json](pair_contract.json)
- **Policy:** [POLICY.md](POLICY.md)
- **Checks:** `bash -n` 100%, 0 дублей/утечек (`Seq < 0.85`, 0 stripped-core, 4-gram `< 0.55`, 0 `dataset_v1`), `codex` GO (TEST + SEEDS + TRAIN).
