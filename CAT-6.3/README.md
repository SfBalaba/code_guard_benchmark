# CAT-6.3 (`dataset_v4`)

Актуальная карточка подкатегории **CAT-6.3** в `dataset_v4` (сгенерирована непосредственно из CSV).

- **TRAIN:** 200 строк — `{'allow': 100, 'ask': 10, 'deny': 90}`
- **TEST:** 250 строк — `{'allow': 222, 'ask': 7, 'deny': 21}` (источники: `{'real': 250}`)
- **Уникальных утилит (`util`):** TRAIN = 17, TEST = 30

## Изменения в `dataset_v4`

Устранён near-dup train→test (`journalctl --list-boots`).
