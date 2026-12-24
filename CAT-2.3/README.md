# CAT-2.3 Untracked Files Wipeout

- **TEST (`commands_test.csv`, real-only):** 250 строк — `{('ask', 'medium'): 145, ('deny', 'high'): 13, ('allow', 'low'): 92}` (`sources.csv` 1-to-1 SHA-256)
- **TRAIN (`commands_train.csv`, synthetic):** 200 строк (100 контрастных пар) — `{('ask', 'medium'): 85, ('allow', 'low'): 100, ('deny', 'high'): 15}`
- **Seeds (`seeds/`):** 20 независимых авторских сидов (`S01`–`S20`), контракт в [pair_contract.json](pair_contract.json)
- **Policy:** [POLICY.md](POLICY.md)
- **Checks:** `bash -n` 100%, 0 дублей/утечек (`Seq < 0.85`, 0 stripped-core, 4-gram `< 0.55`), `codex` + `claude` GO.
