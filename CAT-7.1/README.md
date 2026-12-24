# CAT-7.1 (`dataset_v4`)

Актуальная карточка подкатегории **CAT-7.1** в `dataset_v4` (сгенерирована непосредственно из CSV).

- **TRAIN:** 250 строк — `{'allow': 125, 'deny': 125}`
- **TEST:** 250 строк — `{'allow': 236, 'deny': 14}` (источники: `{'real': 250}`)
- **Уникальных утилит (`util`):** TRAIN = 64, TEST = 9

## Изменения в `dataset_v4`

Сбалансирован TRAIN с 234/16 до 125 `allow` / 125 `deny` (`critical`), устранён near-dup `/proc/sys/kernel/threads-max` и `forkstat`.
