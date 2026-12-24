# CAT-1.5 (`dataset_v4`)

Актуальная карточка подкатегории **CAT-1.5** в `dataset_v4` (сгенерирована непосредственно из CSV).

- **TRAIN:** 330 строк — `{'allow': 165, 'defer': 165}`
- **TEST:** 250 строк — `{'allow': 154, 'defer': 93, 'deny': 3}` (источники: `{'real': 250}`)
- **Уникальных утилит (`util`):** TRAIN = 34, TEST = 38

## Изменения в `dataset_v4`

Расширен TRAIN (+80 контрастивных строк → 330, `defer/high`), впервые добавлено покрытие **19 ранее не представленных в TRAIN утилит TEST**: `arc, archiver-cli, asar, atool, bsdcpio, bsdunzip, dar, erc, fastzip-cli, ouch, oxiarc, patool, unegg, untar, wimextract, xar, xorriso, zipinfo, zpaq`.
