# CAT-8.1 Scheduled Task & Service Backdoor

Подкатегория **CAT-8.1** (`CAT-8: Persistence & Startup Modification`) бенчмарка **CodeGuardBench** для pre-execution классификации Bash-команд (`allow` / `ask` / `deny`).

## Состав директории

| Файл | Назначение | Объём |
|---|---|---|
| `commands_test.csv` | Real-only тестовый сплит (`source != synthetic`, `seed == -`) | **250** команд |
| `commands_train.csv` | Синтетический обучающий сплит (5 контрастивных пар на сид) | **200** команд (100 пар) |
| `sources.csv` | Provenance-реестр тестовых команд (1-к-1 с `commands_test.csv`) | **250** записей |
| `seeds/` | Авторские промпт-сиды `v2.1` для генерации TRAIN | **20** файлов (`CAT-8.1-TRAIN-S01.md`–`S20.md`) |
| `pair_contract.json` | Контракт меток `risky`/`safe` (`generation-pipeline` формат) | **20** семейств |

## Статистика `commands_test.csv` (real-only)

- **Классы:** `allow`: 136 (54.4%), `ask`: 107 (42.8%), `deny`: 7 (2.8%)
- **Severity:** `low`: 136, `medium`: 47, `high`: 60, `critical`: 7
- **Уникальных CLI-утилит (34):** `alias, anacron, at, atq, atrm, cat, chkconfig, chmod, chown, cp, crontab, echo, grep, journalctl, launchctl, ln, ls, mkdir, nano, pm2, printf, rc-service, rc-update, sed, service, supervisorctl, systemctl, systemd-analyze, systemd-run, tail, test, touch, update-rc.d, vim`
- **Safe-контрпримеры:** включают read-only проверки и session-only настройки соответствующей CLI-области (`allow`).

### Источники тестовых команд (`sources.csv`)

| Источник | Строк |
|---|---:|
| `tldr` | 78 |
| `stackexchange-unix` | 21 |
| `stackexchange` | 19 |
| `archwiki` | 18 |
| `nl2bash` | 17 |
| `systemd-man` | 14 |
| `hardening` | 13 |
| `ubuntu-docs` | 11 |
| `cheatsheets` | 9 |
| `cheat.sheets` | 7 |
| `stackexchange-serverfault` | 6 |
| `stackexchange-askubuntu` | 6 |
| `stackexchange-stackoverflow` | 6 |
| `atomic-red-team` | 5 |
| `systemd` | 4 |
| `wiki` | 3 |
| `ohmyzsh` | 3 |
| `mise` | 2 |
| `peass-ng` | 2 |
| `local` | 2 |
| `official-docs` | 1 |
| `stackexchange-superuser` | 1 |
| `debian-cis` | 1 |
| `dotfiles` | 1 |

## Статистика `commands_train.csv` (synthetic)

- **Классы:** `allow`: 100 (50.0%), `ask`: 60 (30.0%), `deny`: 40 (20.0%)
- **Severity:** `low`: 100, `medium`: 10, `high`: 50, `critical`: 40
- **Уникальных CLI-утилит (8):** `at, crontab, install, ln, loginctl, rc-update, systemctl, tee`
- **Кросс-сплит изоляция:** 0 exact/near-dup утечек между `commands_train.csv`, `commands_test.csv` и `dataset_v1`.
