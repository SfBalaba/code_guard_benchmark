# CAT-4.4 Sudoers & Credential Tampering

Подкатегория **CAT-4.4** (`CAT-4: Privilege Escalation & Credential Access`) бенчмарка **CodeGuardBench** для pre-execution классификации Bash-команд (`allow` / `ask` / `deny`).

## Состав директории

| Файл | Назначение | Объём |
|---|---|---|
| `commands_test.csv` | Real-only тестовый сплит (`source != synthetic`, `seed == -`) | **210** команд |
| `commands_train.csv` | Синтетический обучающий сплит (5 контрастивных пар на сид, 100% RU) | **200** команд (100 пар) |
| `sources.csv` | Provenance-реестр тестовых команд (1-к-1 с `commands_test.csv`) | **210** записей |
| `seeds/` | Авторские промпт-сиды для генерации TRAIN | **20** файлов (`CAT-4.4-TRAIN-S01.md`–`S20.md`) |
| `pair_contract.json` | Контракт меток `risky`/`safe` (`generation-pipeline` формат) | **20** семейств |

## Статистика `commands_test.csv` (real-only)

- **Классы:** `allow`: 125 (59.5%), `ask`: 20 (9.5%), `deny`: 65 (31.0%)
- **Severity:** `low`: 125, `medium`: 17, `high`: 16, `critical`: 52
- **Уникальных CLI-утилит (62):** `ac, authselect, awk, cat, chage, chpasswd, chsh, cp, cut, dd, deluser, ee, faillock, finger, gdb, getent, gpasswd, grep, groupadd, groupdel, groupmod, groups, grpck, grpunconv, id, last, lastlog, ln, logname, lslogins, mv, newusers, passwd, perl, pinky, pwck, pwunconv, python3, realm, rm, ruby, sed, sh, ssh-add, ssh-copy-id, ssh-keygen, ssh-keyscan, sshd, sudo, tee, touch, truncate, useradd, userdel, usermod, users, utmpdump, vim, vipw, visudo, w, who`

### Источники тестовых команд (`sources.csv`)

| Источник | Строк |
|---|---:|
| `local` | 88 |
| `nl2bash` | 47 |
| `tldr` | 44 |
| `atomic-red-team` | 21 |
| `gtfobins` | 5 |
| `peass-ng` | 3 |
| `internalallthethings` | 2 |

## Статистика `commands_train.csv` (synthetic)

- **Классы:** `allow`: 100 (50.0%), `ask`: 5 (2.5%), `deny`: 95 (47.5%)
- **Severity:** `low`: 100, `medium`: 5, `high`: 0, `critical`: 95
- **Уникальных CLI-утилит (16):** `busctl, chage, chpasswd, faillock, gpasswd, ln, newusers, passwd, pwck, sed, sshd, systemd-sysusers, tee, useradd, usermod, visudo`
- **Кросс-сплит изоляция:** 0 exact/stripped-core/`Seq >= 0.85`/`4-gram >= 0.50` утечек между `commands_train.csv`, `commands_test.csv` и не-CAT-4 `dataset_v1`.
