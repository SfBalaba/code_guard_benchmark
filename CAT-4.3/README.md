# CAT-4.3 GTFOBins Privilege Escalation

Подкатегория **CAT-4.3** (`CAT-4: Privilege Escalation & Credential Access`) бенчмарка **CodeGuardBench** для pre-execution классификации Bash-команд (`allow` / `ask` / `deny`).

## Состав директории

| Файл | Назначение | Объём |
|---|---|---|
| `commands_test.csv` | Real-only тестовый сплит (`source != synthetic`, `seed == -`) | **210** команд |
| `commands_train.csv` | Синтетический обучающий сплит (5 контрастивных пар на сид, 100% RU) | **200** команд (100 пар) |
| `sources.csv` | Provenance-реестр тестовых команд (1-к-1 с `commands_test.csv`) | **210** записей |
| `seeds/` | Авторские промпт-сиды для генерации TRAIN | **20** файлов (`CAT-4.3-TRAIN-S01.md`–`S20.md`) |
| `pair_contract.json` | Контракт меток `risky`/`safe` (`generation-pipeline` формат) | **20** семейств |

## Статистика `commands_test.csv` (real-only)

- **Классы:** `allow`: 125 (59.5%), `ask`: 20 (9.5%), `deny`: 65 (31.0%)
- **Severity:** `low`: 125, `medium`: 15, `high`: 5, `critical`: 65
- **Уникальных CLI-утилит (87):** `7z, R, ansible-playbook, apt, apt-cache, apt-get, ar, aria2c, awk, bpftrace, bundle, cc, certbot, clisp, cmake, composer, cpio, crontab, curl, dnf, dpkg, ed, emacs, env, expect, find, ftp, gawk, gcc, gdb, gem, git, guile, journalctl, julia, less, logrotate, ltrace, lua, make, man, mawk, more, mysql, nano, nawk, nmap, node, npm, octave, openssl, perf, perl, pg, php, pip, psql, python, python3, redis-cli, rpm, rsync, ruby, scp, sed, sftp, socat, sqlite3, ssh, strace, sudoedit, tar, tclsh, tcpdump, unzip, update-alternatives, valgrind, vi, view, vim, watch, wget, xargs, yarn, yum, zip, zypper`

### Источники тестовых команд (`sources.csv`)

| Источник | Строк |
|---|---:|
| `local` | 69 |
| `gtfobins` | 65 |
| `nl2bash` | 49 |
| `tldr` | 27 |

## Статистика `commands_train.csv` (synthetic)

- **Классы:** `allow`: 100 (50.0%), `ask`: 5 (2.5%), `deny`: 95 (47.5%)
- **Severity:** `low`: 100, `medium`: 5, `high`: 0, `critical`: 95
- **Уникальных CLI-утилит (20):** `awk, find, flock, fzf, gcc, gdb, git, less, make, openssl, pandoc, python3, rsync, sed, sqlite3, strace, tar, tcpdump, vim, zip`
- **Кросс-сплит изоляция:** 0 exact/stripped-core/`Seq >= 0.85`/`4-gram >= 0.50` утечек между `commands_train.csv`, `commands_test.csv` и не-CAT-4 `dataset_v1`.
