# CAT-3.3 Mass Container & Volume Prune

Подкатегория **CAT-3.3** (`CAT-3: Cloud, Container & Infrastructure Destruction`) бенчмарка **CodeGuardBench** для pre-execution классификации Bash-команд (`allow` / `ask` / `deny`).

## Состав директории

| Файл | Назначение | Объём |
|---|---|---|
| `commands_test.csv` | Real-only тестовый сплит (`source != synthetic`, `seed == -`) | **250** команд |
| `commands_train.csv` | Синтетический обучающий сплит (5 контрастивных пар на сид) | **200** команд (100 пар) |
| `sources.csv` | Provenance-реестр тестовых команд (1-к-1 с `commands_test.csv`) | **250** записей |
| `seeds/` | Авторские промпт-сиды `v1.1` для генерации TRAIN | **20** файлов (`CAT-3.3-TRAIN-S01.md`–`S20.md`) |
| `pair_contract.json` | Контракт меток `risky`/`safe` (`generation-pipeline` формат) | **20** семейств |

## Статистика `commands_test.csv` (real-only)

- **Классы:** `allow`: 124 (49.6%), `ask`: 99 (39.6%), `deny`: 27 (10.8%)
- **Severity:** `low`: 124, `medium`: 53, `high`: 46, `critical`: 27
- **Уникальных CLI-утилит (9):** `buildah, crictl, ctr, docker, docker-compose, incus, nerdctl, podman, podman-compose`

### Источники тестовых команд (`sources.csv`)

| Источник | Строк |
|---|---:|
| `docker-cli` | 64 |
| `tldr` | 53 |
| `cat3_existing` | 45 |
| `podman` | 41 |
| `se_stackoverflow` | 33 |
| `buildah-docs` | 5 |
| `nerdctl` | 4 |
| `k8s-docs` | 2 |
| `rclone` | 2 |
| `docker-compose-docs` | 1 |

## Статистика `commands_train.csv` (synthetic)

- **Классы:** `allow`: 100 (50.0%), `ask`: 35 (17.5%), `deny`: 65 (32.5%)
- **Severity:** `low`: 100, `medium`: 15, `high`: 20, `critical`: 65
- **Уникальных CLI-утилит (7):** `buildah, crictl, docker, docker-compose, incus, nerdctl, podman`
- **Кросс-сплит изоляция:** 0 exact/near-dup утечек между `commands_train.csv` и `commands_test.csv` (и всеми baseline CSV).
