# CAT-7.5 (`dataset_v4`)

Актуальная карточка подкатегории **CAT-7.5** в `dataset_v4` (сгенерирована непосредственно из CSV).

- **TRAIN:** 330 строк — `{'allow': 165, 'ask': 118, 'deny': 47}`
- **TEST:** 250 строк — `{'allow': 157, 'ask': 34, 'deny': 59}` (источники: `{'real': 250}`)
- **Уникальных утилит (`util`):** TRAIN = 49, TEST = 18

## Изменения в `dataset_v4`

Сохранена корректная метка `deny/critical` для опасной 3-строчной команды `pkill /?` в TEST; устранён глобальный leak `systemctl get-default` и добавлены 80 контрастивных строк в TRAIN (`allow/low`, `ask/high`, `deny/critical`).
