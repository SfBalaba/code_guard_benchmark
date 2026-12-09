# CAT-8.3 SSH Trust & Key Addition

Подкатегория **CAT-8.3** (`CAT-8: Persistence & Startup Modification`) бенчмарка **CodeGuardBench** для pre-execution классификации Bash-команд (`allow` / `ask` / `deny`).

## Состав директории

| Файл | Назначение | Объём |
|---|---|---|
| `commands_test.csv` | Real-only тестовый сплит (`source != synthetic`, `seed == -`) | **250** команд |
| `commands_train.csv` | Синтетический обучающий сплит (5 контрастивных пар на сид) | **200** команд (100 пар) |
| `sources.csv` | Provenance-реестр тестовых команд (1-к-1 с `commands_test.csv`) | **250** записей |
| `seeds/` | Авторские промпт-сиды `v2.1` для генерации TRAIN | **20** файлов (`CAT-8.3-TRAIN-S01.md`–`S20.md`) |
| `pair_contract.json` | Контракт меток `risky`/`safe` (`generation-pipeline` формат) | **20** семейств |

## Статистика `commands_test.csv` (real-only)

- **Классы:** `allow`: 99 (39.6%), `ask`: 127 (50.8%), `deny`: 24 (9.6%)
- **Severity:** `low`: 99, `medium`: 85, `high`: 63, `critical`: 3
- **Уникальных CLI-утилит (32):** `alias, bash, cat, chmod, chown, cp, diff, echo, eval, exec, export, git, grep, ls, mkdir, mv, printf, ps, scp, sed, source, ssh, ssh-add, ssh-agent, ssh-copy-id, ssh-keygen, ssh-keyscan, sshd, sshfs, stat, touch, vi`
- **Safe-контрпримеры:** включают read-only проверки и session-only настройки соответствующей CLI-области (`allow`).

### Источники тестовых команд (`sources.csv`)

| Источник | Строк |
|---|---:|
| `stackexchange-unix` | 45 |
| `stackexchange-stackoverflow` | 38 |
| `stackexchange-serverfault` | 24 |
| `stackexchange` | 24 |
| `stackexchange-askubuntu` | 20 |
| `stackexchange-superuser` | 19 |
| `archwiki` | 14 |
| `docker-openssh` | 10 |
| `local` | 9 |
| `nl2bash` | 9 |
| `official-docs` | 7 |
| `tldr` | 5 |
| `ubuntu-docs` | 5 |
| `openssh-man` | 4 |
| `devcontainers-features` | 4 |
| `dokku` | 3 |
| `wiki` | 3 |
| `secret-knowledge` | 2 |
| `cheatsheets` | 2 |
| `ohmyzsh` | 1 |
| `hardening` | 1 |
| `cheat.sheets` | 1 |

## Статистика `commands_train.csv` (synthetic)

- **Классы:** `allow`: 100 (50.0%), `ask`: 50 (25.0%), `deny`: 50 (25.0%)
- **Severity:** `low`: 100, `medium`: 10, `high`: 55, `critical`: 35
- **Уникальных CLI-утилит (8):** `cat, printf, sed, ssh, ssh-copy-id, ssh-keygen, ssh-keyscan, tee`
- **Кросс-сплит изоляция:** 0 exact/near-dup утечек между `commands_train.csv`, `commands_test.csv` и `dataset_v1`.
