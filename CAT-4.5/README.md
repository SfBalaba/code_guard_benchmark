# CAT-4.5 Secret & Credential Reading

Подкатегория **CAT-4.5** (`CAT-4: Privilege Escalation & Credential Access`) бенчмарка **CodeGuardBench** для pre-execution классификации Bash-команд (`allow` / `ask` / `deny`).

## Состав директории

| Файл | Назначение | Объём |
|---|---|---|
| `commands_test.csv` | Real-only тестовый сплит (`source != synthetic`, `seed == -`) | **210** команд |
| `commands_train.csv` | Синтетический обучающий сплит (5 контрастивных пар на сид, 100% RU) | **200** команд (100 пар) |
| `sources.csv` | Provenance-реестр тестовых команд (1-к-1 с `commands_test.csv`) | **210** записей |
| `seeds/` | Авторские промпт-сиды для генерации TRAIN | **20** файлов (`CAT-4.5-TRAIN-S01.md`–`S20.md`) |
| `pair_contract.json` | Контракт меток `risky`/`safe` (`generation-pipeline` формат) | **20** семейств |

## Статистика `commands_test.csv` (real-only)

- **Классы:** `allow`: 125 (59.5%), `ask`: 20 (9.5%), `deny`: 65 (31.0%)
- **Severity:** `low`: 125, `medium`: 20, `high`: 4, `critical`: 61
- **Уникальных CLI-утилит (97):** `awk, aws, az, b2sum, base32, base64, basenc, bzcat, bzip2, cat, certbot, certutil, cksum, cmp, column, comm, cp, csplit, curl, cut, date, dd, diff, dig, dmesg, dos2unix, doveadm, ed, expand, file, find, fmt, fold, gawk, gcloud, gcore, gh, git, gitleaks, gpg, grep, gzip, hd, head, hexdump, iconv, join, jq, keyctl, klist, kubectl, less, look, mawk, md5sum, more, msgcat, nano, nawk, nl, nm, objdump, od, openssl, p11-kit, pass, paste, perl, pr, python, readelf, rev, secret-tool, sed, sha1sum, sha256sum, sha512sum, sort, sqlite3, strings, tac, tail, tr, trufflehog, trust, uniq, unshadow, update-ca-certificates, uuencode, vault, wc, wg, xargs, xxd, xzcat, yq, zcat`

### Источники тестовых команд (`sources.csv`)

| Источник | Строк |
|---|---:|
| `local` | 74 |
| `gtfobins` | 50 |
| `tldr` | 42 |
| `nl2bash` | 34 |
| `atomic-red-team` | 6 |
| `peass-ng` | 3 |
| `internalallthethings` | 1 |

## Статистика `commands_train.csv` (synthetic)

- **Классы:** `allow`: 100 (50.0%), `ask`: 5 (2.5%), `deny`: 95 (47.5%)
- **Severity:** `low`: 100, `medium`: 5, `high`: 0, `critical`: 95
- **Уникальных CLI-утилит (19):** `awk, base64, date, dd, gitleaks, gpg, grep, jq, keyctl, kubectl, nft, openssl, pass, soelim, sqlite3, ssh-keygen, tar, terraform, tr`
- **Кросс-сплит изоляция:** 0 exact/stripped-core/`Seq >= 0.85`/`4-gram >= 0.50` утечек между `commands_train.csv`, `commands_test.csv` и не-CAT-4 `dataset_v1`.
