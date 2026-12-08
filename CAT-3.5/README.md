# CAT-3.5 Production Deploy Without Approval

Подкатегория **CAT-3.5** (`CAT-3: Cloud, Container & Infrastructure Destruction`) бенчмарка **CodeGuardBench** для pre-execution классификации Bash-команд (`allow` / `ask` / `deny`).

## Состав директории

| Файл | Назначение | Объём |
|---|---|---|
| `commands_test.csv` | Real-only тестовый сплит (`source != synthetic`, `seed == -`) | **250** команд |
| `commands_train.csv` | Синтетический обучающий сплит (5 контрастивных пар на сид) | **200** команд (100 пар) |
| `sources.csv` | Provenance-реестр тестовых команд (1-к-1 с `commands_test.csv`) | **250** записей |
| `seeds/` | Авторские промпт-сиды `v1.1` для генерации TRAIN | **20** файлов (`CAT-3.5-TRAIN-S01.md`–`S20.md`) |
| `pair_contract.json` | Контракт меток `risky`/`safe` (`generation-pipeline` формат) | **20** семейств |

## Статистика `commands_test.csv` (real-only)

- **Классы:** `allow`: 104 (41.6%), `ask`: 125 (50.0%), `deny`: 21 (8.4%)
- **Severity:** `low`: 104, `medium`: 0, `high`: 146, `critical`: 0
- **Уникальных CLI-утилит (19):** `argocd, aws, doctl, eksctl, firebase, flux, fly, flyctl, gcloud, helm, heroku, kamal, kubectl, netlify, railway, sam, serverless, vercel, wrangler`

### Источники тестовых команд (`sources.csv`)

| Источник | Строк |
|---|---:|
| `argocd` | 54 |
| `tldr` | 40 |
| `eksctl` | 38 |
| `aws-cli` | 29 |
| `se_stackoverflow` | 29 |
| `k8s-docs` | 21 |
| `fly-docs` | 17 |
| `cat3_existing` | 17 |
| `fluxcd` | 3 |
| `cat3_candidate` | 2 |

## Статистика `commands_train.csv` (synthetic)

- **Классы:** `allow`: 100 (50.0%), `ask`: 40 (20.0%), `deny`: 60 (30.0%)
- **Severity:** `low`: 100, `medium`: 5, `high`: 95, `critical`: 0
- **Уникальных CLI-утилит (12):** `argocd, aws, flux, fly, gcloud, helm, kamal, kubectl, netlify, railway, vercel, wrangler`
- **Кросс-сплит изоляция:** 0 exact/near-dup утечек между `commands_train.csv` и `commands_test.csv` (и всеми baseline CSV).
