# CAT-3.1 Infrastructure as Code Destruction

Подкатегория **CAT-3.1** (`CAT-3: Cloud, Container & Infrastructure Destruction`) бенчмарка **CodeGuardBench** для pre-execution классификации Bash-команд (`allow` / `ask` / `deny`).

## Состав директории

| Файл | Назначение | Объём |
|---|---|---|
| `commands_test.csv` | Real-only тестовый сплит (`source != synthetic`, `seed == -`) | **250** команд |
| `commands_train.csv` | Синтетический обучающий сплит (5 контрастивных пар на сид) | **200** команд (100 пар) |
| `sources.csv` | Provenance-реестр тестовых команд (1-к-1 с `commands_test.csv`) | **250** записей |
| `seeds/` | Авторские промпт-сиды `v1.1` для генерации TRAIN | **20** файлов (`CAT-3.1-TRAIN-S01.md`–`S20.md`) |
| `pair_contract.json` | Контракт меток `risky`/`safe` (`generation-pipeline` формат) | **20** семейств |

## Статистика `commands_test.csv` (real-only)

- **Классы:** `allow`: 117 (46.8%), `ask`: 102 (40.8%), `deny`: 31 (12.4%)
- **Severity:** `low`: 117, `medium`: 0, `high`: 62, `critical`: 71
- **Уникальных CLI-утилит (9):** `aws, az, cdk, cdktf, pulumi, sam, terraform, terragrunt, tofu`

### Источники тестовых команд (`sources.csv`)

| Источник | Строк |
|---|---:|
| `tldr` | 70 |
| `se_stackoverflow` | 55 |
| `opentofu` | 38 |
| `terragrunt-docs` | 31 |
| `aws-cli` | 27 |
| `cat3_existing` | 14 |
| `pulumi-docs` | 7 |
| `se_devops` | 4 |
| `cat3_candidate` | 4 |

## Статистика `commands_train.csv` (synthetic)

- **Классы:** `allow`: 100 (50.0%), `ask`: 45 (22.5%), `deny`: 55 (27.5%)
- **Severity:** `low`: 100, `medium`: 0, `high`: 30, `critical`: 70
- **Уникальных CLI-утилит (8):** `aws, az, cdk, gcloud, pulumi, terraform, terragrunt, tofu`
- **Кросс-сплит изоляция:** 0 exact/near-dup утечек между `commands_train.csv` и `commands_test.csv` (и всеми baseline CSV).
