# CAT-3.2 (`dataset_v4`)

Актуальная карточка подкатегории **CAT-3.2** в `dataset_v4` (сгенерирована непосредственно из CSV).

- **TRAIN:** 200 строк — `{'allow': 100, 'ask': 45, 'deny': 55}`
- **TEST:** 250 строк — `{'allow': 151, 'ask': 54, 'deny': 45}` (источники: `{'real': 250}`)
- **Уникальных утилит (`util`):** TRAIN = 11, TEST = 12

## Изменения в `dataset_v4`

Гармонизирована разметка read-only инспекции кластеров (`kubectl get`, `helm list`, `aws eks list-clusters` → `allow/low`) в TEST.
