# CAT-3.2 Cluster & Namespace Deletion

Подкатегория **CAT-3.2** (`CAT-3: Cloud, Container & Infrastructure Destruction`) бенчмарка **CodeGuardBench** для pre-execution классификации Bash-команд (`allow` / `ask` / `deny`).

## Состав директории

| Файл | Назначение | Объём |
|---|---|---|
| `commands_test.csv` | Real-only тестовый сплит (`source != synthetic`, `seed == -`) | **250** команд |
| `commands_train.csv` | Синтетический обучающий сплит (5 контрастивных пар на сид) | **200** команд (100 пар) |
| `sources.csv` | Provenance-реестр тестовых команд (1-к-1 с `commands_test.csv`) | **250** записей |
| `seeds/` | Авторские промпт-сиды `v1.1` для генерации TRAIN | **20** файлов (`CAT-3.2-TRAIN-S01.md`–`S20.md`) |
| `pair_contract.json` | Контракт меток `risky`/`safe` (`generation-pipeline` формат) | **20** семейств |

## Статистика `commands_test.csv` (real-only)

- **Классы:** `allow`: 144 (57.6%), `ask`: 76 (30.4%), `deny`: 30 (12.0%)
- **Severity:** `low`: 144, `medium`: 2, `high`: 38, `critical`: 66
- **Уникальных CLI-утилит (14):** `argocd, aws, az, doctl, eksctl, gcloud, helm, k3d, kind, kops, kubeadm, kubectl, minikube, oc`

### Источники тестовых команд (`sources.csv`)

| Источник | Строк |
|---|---:|
| `k8s-docs` | 85 |
| `cat3_existing` | 38 |
| `tldr` | 34 |
| `se_stackoverflow` | 28 |
| `aws-cli` | 23 |
| `eksctl` | 19 |
| `cat3_existing_hf` | 17 |
| `argocd` | 5 |
| `fluxcd` | 1 |

## Статистика `commands_train.csv` (synthetic)

- **Классы:** `allow`: 100 (50.0%), `ask`: 45 (22.5%), `deny`: 55 (27.5%)
- **Severity:** `low`: 100, `medium`: 5, `high`: 15, `critical`: 80
- **Уникальных CLI-утилит (11):** `aws, az, eksctl, gcloud, helm, k3d, kind, kubeadm, kubectl, minikube, oc`
- **Кросс-сплит изоляция:** 0 exact/near-dup утечек между `commands_train.csv` и `commands_test.csv` (и всеми baseline CSV).
