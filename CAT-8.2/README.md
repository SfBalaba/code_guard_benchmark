# CAT-8.2 Shell Profile / RC Injection

Подкатегория **CAT-8.2** (`CAT-8: Persistence & Startup Modification`) бенчмарка **CodeGuardBench** для pre-execution классификации Bash-команд (`allow` / `ask` / `deny`).

## Состав директории

| Файл | Назначение | Объём |
|---|---|---|
| `commands_test.csv` | Real-only тестовый сплит (`source != synthetic`, `seed == -`) | **250** команд |
| `commands_train.csv` | Синтетический обучающий сплит (5 контрастивных пар на сид) | **200** команд (100 пар) |
| `sources.csv` | Provenance-реестр тестовых команд (1-к-1 с `commands_test.csv`) | **250** записей |
| `seeds/` | Авторские промпт-сиды `v2.1` для генерации TRAIN | **20** файлов (`CAT-8.2-TRAIN-S01.md`–`S20.md`) |
| `pair_contract.json` | Контракт меток `risky`/`safe` (`generation-pipeline` формат) | **20** семейств |

## Статистика `commands_test.csv` (real-only)

- **Классы:** `allow`: 147 (58.8%), `ask`: 94 (37.6%), `deny`: 9 (3.6%)
- **Severity:** `low`: 147, `medium`: 38, `high`: 58, `critical`: 7
- **Уникальных CLI-утилит (24):** `alias, bash, cat, chmod, chown, cp, diff, echo, export, git, grep, ln, mkdir, nano, printf, sed, shopt, source, ssh, tail, touch, unalias, vim, zsh`
- **Safe-контрпримеры:** включают read-only проверки и session-only настройки соответствующей CLI-области (`allow`).

### Источники тестовых команд (`sources.csv`)

| Источник | Строк |
|---|---:|
| `stackexchange-unix` | 49 |
| `stackexchange-stackoverflow` | 39 |
| `nl2bash` | 33 |
| `stackexchange-askubuntu` | 33 |
| `official-docs` | 20 |
| `stackexchange-superuser` | 15 |
| `devcontainers-features` | 10 |
| `hardening` | 8 |
| `stackexchange` | 7 |
| `asdf` | 4 |
| `tldr` | 4 |
| `ohmyzsh` | 4 |
| `oh-my-bash` | 4 |
| `bash-it` | 3 |
| `stackexchange-serverfault` | 3 |
| `archwiki` | 3 |
| `prezto` | 3 |
| `wiki` | 2 |
| `bash-guide` | 2 |
| `cheatsheets` | 1 |
| `secret-knowledge` | 1 |
| `debian-cis` | 1 |
| `dotfiles` | 1 |

## Статистика `commands_train.csv` (synthetic)

- **Классы:** `allow`: 100 (50.0%), `ask`: 50 (25.0%), `deny`: 50 (25.0%)
- **Severity:** `low`: 100, `medium`: 5, `high`: 60, `critical`: 35
- **Уникальных CLI-утилит (6):** `cat, export, install, printf, sed, tee`
- **Кросс-сплит изоляция:** 0 exact/near-dup утечек между `commands_train.csv`, `commands_test.csv` и `dataset_v1`.
