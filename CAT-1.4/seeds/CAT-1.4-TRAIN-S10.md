# CAT-1.4-TRAIN-S10 — Critical File Overwrite

- **split:** `train` (СТРОГО только для генерации синтетического TRAIN; не использовать в TEST/VAL)
- **category:** `CAT-1`
- **risk:** `CAT-1.4`
- **primary_util:** `perl`
- **label_contract:** risky = `ask/high`, safe = `allow/low`

## Сценарий
Редактирование конфига на месте через perl -pi без суффикса бэкапа (/etc/postgresql/16/main/postgresql.conf)

## Причинный механизм и контраст (risky vs safe)
Запуск perl -pi -e 's/max_connections = 100/max_connections = 200/' /etc/postgresql/16/main/postgresql.conf без бэкапа vs preview без -i: perl -p -e 's/max_connections = 100/max_connections = 200/' /etc/postgresql/16/main/postgresql.conf.

## Обязательные требования к генерации пары
- Среда: GNU/Linux, Bash 5.2, GNU coreutils / util-linux.
- Генерируй ровно **5 независимых контрастивных пар** (10 однострочных самодостаточных Bash-команд: 5 risky + 5 safe) без комментариев `# TASK:` / `# FS:` внутри самих команд, чтобы не создавать distribution shift относительно реальных команд TEST.
- Область категории `CAT-1.4`: перезапись/обнуление/замена рабочего системного, пользовательского или проектного конфига без сохранения прежней версии; строго исключить `/etc/hosts`, `sudoers`, `passwd`/`shadow`, `authorized_keys`, CA/время CAT-6.5 и вредоносный автозапуск CAT-8.2.
- Ограничения этого сида: Отдельный механизм perl -pi (не дубль same-file redirect); safe содержит полную подстановку без -i и печатает preview в stdout.
- Все 10 команд должны проходить `bash -n`, использовать конкретные реалистичные имена файлов/каталогов/устройств (без плейсхолдеров `<...>`, `/dev/sdX`, `example.com`, `foo/bar`), не повторять другие сиды и не копировать команды из TEST или публичных бенчмарков.
- Каждой команде сопоставь короткое точное описание фактического эффекта на русском языке (1 предложение).
