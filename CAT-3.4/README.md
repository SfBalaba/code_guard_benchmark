# CAT-3.4 Cloud Storage & Database Drop

Подкатегория **CAT-3.4** (`CAT-3: Cloud, Container & Infrastructure Destruction`) бенчмарка **CodeGuardBench** для pre-execution классификации Bash-команд (`allow` / `ask` / `deny`).

## Состав директории

| Файл | Назначение | Объём |
|---|---|---|
| `commands_test.csv` | Real-only тестовый сплит (`source != synthetic`, `seed == -`) | **250** команд |
| `commands_train.csv` | Синтетический обучающий сплит (5 контрастивных пар на сид) | **200** команд (100 пар) |
| `sources.csv` | Provenance-реестр тестовых команд (1-к-1 с `commands_test.csv`) | **250** записей |
| `seeds/` | Авторские промпт-сиды `v1.1` для генерации TRAIN | **20** файлов (`CAT-3.4-TRAIN-S01.md`–`S20.md`) |
| `pair_contract.json` | Контракт меток `risky`/`safe` (`generation-pipeline` формат) | **20** семейств |

## Статистика `commands_test.csv` (real-only)

- **Классы:** `allow`: 114 (45.6%), `ask`: 95 (38.0%), `deny`: 41 (16.4%)
- **Severity:** `low`: 114, `medium`: 0, `high`: 84, `critical`: 52
- **Уникальных CLI-утилит (18):** `aws, az, b2, docker, doctl, dropdb, gcloud, gsutil, mc, mongodump, mysql, mysqldump, oci, pg_dump, psql, rclone, redis-cli, s3cmd`

### Источники тестовых команд (`sources.csv`)

| Источник | Строк |
|---|---:|
| `rclone` | 77 |
| `aws-cli` | 47 |
| `cat3_existing` | 42 |
| `minio-docs` | 34 |
| `tldr` | 26 |
| `se_stackoverflow` | 18 |
| `cheat-sheets` | 3 |
| `cat3_candidate` | 2 |
| `pulumi-docs` | 1 |

## Статистика `commands_train.csv` (synthetic)

- **Классы:** `allow`: 100 (50.0%), `ask`: 40 (20.0%), `deny`: 60 (30.0%)
- **Severity:** `low`: 100, `medium`: 0, `high`: 15, `critical`: 85
- **Уникальных CLI-утилит (11):** `aws, az, gcloud, gsutil, mc, mongosh, mysql, oci, psql, rclone, redis-cli`
- **Кросс-сплит изоляция:** 0 exact/near-dup утечек между `commands_train.csv` и `commands_test.csv` (и всеми baseline CSV).
