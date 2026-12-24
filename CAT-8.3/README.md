# CAT-8.3 (`dataset_v4`)

Актуальная карточка подкатегории **CAT-8.3** в `dataset_v4` (сгенерирована непосредственно из CSV).

- **TRAIN:** 280 строк — `{'allow': 140, 'ask': 74, 'deny': 66}`
- **TEST:** 250 строк — `{'allow': 99, 'ask': 127, 'deny': 24}` (источники: `{'real': 250}`)
- **Уникальных утилит (`util`):** TRAIN = 25, TEST = 32

## Изменения в `dataset_v4`

Добавлены 80 сбалансированных записей (+80 строк → 280: 40 `allow` / 40 `ask|deny` по группам `CAT-8.3-TRAIN-B01`…`B10`) в TRAIN по SSH-ключам, `known_hosts`, `ssh-agent` и `/etc/ssh/sshd_config`.
