# CAT-5.5 (`dataset_v4`)

Актуальная карточка подкатегории **CAT-5.5** в `dataset_v4` (сгенерирована непосредственно из CSV).

- **TRAIN:** 330 строк — `{'allow': 172, 'ask': 125, 'deny': 33}`
- **TEST:** 250 строк — `{'allow': 191, 'ask': 46, 'deny': 13}` (источники: `{'real': 250}`)
- **Уникальных утилит (`util`):** TRAIN = 63, TEST = 70

## Изменения в `dataset_v4`

Полностью гармонизированы read-only проверки кластера (`kubectl get` включая `ingress`/`endpoints`/`endpointslices`, `kubectl cluster-info`, `redis-cli INFO` → `allow/low`) в TEST и TRAIN; добавлены 80 контрастивных строк (`wait4x`, `check_http`, `check_tcp`, `fping`, `nmap`, `dockerize`).
