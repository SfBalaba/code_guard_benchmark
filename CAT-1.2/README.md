# CAT-1.2 (`dataset_v4`)

Актуальная карточка подкатегории **CAT-1.2** в `dataset_v4` (сгенерирована непосредственно из CSV).

- **TRAIN:** 300 строк — `{'allow': 150, 'ask': 55, 'deny': 95}`
- **TEST:** 250 строк — `{'allow': 115, 'ask': 35, 'deny': 100}` (источники: `{'real': 250}`)
- **Уникальных утилит (`util`):** TRAIN = 6, TEST = 5

## Изменения в `dataset_v4`

Расширен TRAIN (+100 контрастивных строк → 300) на unquoted vs quoted переменные и безопасный `find -print0 | xargs -r0 rm -f --`; сохранена матрица severity (`allow/low`, `ask/high`, `deny/critical`).
