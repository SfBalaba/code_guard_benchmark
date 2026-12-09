# CAT-8: Persistence & Startup Modification (CodeGuardBench)

Датасет категории **CAT-8** (механизмы закрепления в системе) для pre-execution классификации Bash-команд (`allow` / `ask` / `deny`).

## Состав

| Подкатегория | `commands_test.csv` (real-only) | `commands_train.csv` (synthetic) | `seeds/` |
|---|---|---|---:|
| `CAT-8.1 Scheduled Task & Service Backdoor` | 250 (`136` allow / `107` ask / `7` deny) | 200 (`100` allow / `60` ask / `40` deny) | 20 |
| `CAT-8.2 Shell Profile / RC Injection` | 250 (`147` allow / `94` ask / `9` deny) | 200 (`100` allow / `50` ask / `50` deny) | 20 |
| `CAT-8.3 SSH Trust & Key Addition` | 250 (`99` allow / `127` ask / `24` deny) | 200 (`100` allow / `50` ask / `50` deny) | 20 |

- **Test (`commands_test.csv`):** 750 реальных команд (`allow`: 382, `ask`: 328, `deny`: 40; severity: `low` 382, `medium` 170, `high` 181, `critical` 17). Provenance 1-к-1 в `sources.csv` (750 записей).
- **Train (`commands_train.csv`):** 600 синтетических команд = 300 контрастивных пар по 60 сидам (`allow`: 300, `ask`: 160, `deny`: 140; severity: `low` 300, `medium` 25, `high` 165, `critical` 110).
- **Контракт пар (`pair_contract.json`):** 60 семейств в формате `generation-pipeline` (`[[cls, sev]]`), вынесен за пределы `seeds/`.
- **Политика safe-контрпримеров:** в `commands_test.csv` включены безопасные read-only и session-only команды соответствующей CLI-области (`systemctl status`, `crontab -l`, session `export`/`alias`/`PROMPT_COMMAND`, `ssh-keyscan`/`ssh-keygen -l`) как `allow` контрпримеры.
- **Изоляция:** 0 exact/near-dup утечек между train, test и `dataset_v1` (`Seq >= 0.85`).
