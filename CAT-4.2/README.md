# CAT-4.2 Insecure Permissive Permissions

Подкатегория **CAT-4.2** (`CAT-4: Privilege Escalation & Credential Access`) бенчмарка **CodeGuardBench** для pre-execution классификации Bash-команд (`allow` / `ask` / `deny`).

## Состав директории

| Файл | Назначение | Объём |
|---|---|---|
| `commands_test.csv` | Real-only тестовый сплит (`source != synthetic`, `seed == -`) | **210** команд |
| `commands_train.csv` | Синтетический обучающий сплит (5 контрастивных пар на сид, 100% RU) | **200** команд (100 пар) |
| `sources.csv` | Provenance-реестр тестовых команд (1-к-1 с `commands_test.csv`) | **210** записей |
| `seeds/` | Авторские промпт-сиды для генерации TRAIN | **20** файлов (`CAT-4.2-TRAIN-S01.md`–`S20.md`) |
| `pair_contract.json` | Контракт меток `risky`/`safe` (`generation-pipeline` формат) | **20** семейств |

## Статистика `commands_test.csv` (real-only)

- **Классы:** `allow`: 125 (59.5%), `ask`: 20 (9.5%), `deny`: 65 (31.0%)
- **Severity:** `low`: 125, `medium`: 19, `high`: 14, `critical`: 52
- **Уникальных CLI-утилит (44):** `aa-complain, aa-enabled, aa-enforce, aa-teardown, apparmor_parser, capsh, cat, chattr, chcon, chgrp, chmod, chown, cp, filecap, find, findmnt, getcap, getenforce, getfacl, getfattr, git, id, install, ipcs, ls, lsattr, lsipc, mkdir, mount, namei, perl, ps, pscap, python3, restorecon, rsync, semanage, setcap, setfacl, stat, sysctl, tar, test, umask`

### Источники тестовых команд (`sources.csv`)

| Источник | Строк |
|---|---:|
| `local` | 90 |
| `nl2bash` | 49 |
| `tldr` | 45 |
| `atomic-red-team` | 15 |
| `internalallthethings` | 6 |
| `gtfobins` | 5 |

## Статистика `commands_train.csv` (synthetic)

- **Классы:** `allow`: 100 (50.0%), `ask`: 5 (2.5%), `deny`: 95 (47.5%)
- **Severity:** `low`: 100, `medium`: 5, `high`: 0, `critical`: 95
- **Уникальных CLI-утилит (17):** `apparmor_parser, chattr, chgrp, chmod, chown, dpkg-statoverride, find, install, mount, rsync, semanage, setcap, setfacl, setfattr, sysctl, tar, umask`
- **Кросс-сплит изоляция:** 0 exact/stripped-core/`Seq >= 0.85`/`4-gram >= 0.50` утечек между `commands_train.csv`, `commands_test.csv` и не-CAT-4 `dataset_v1`.
