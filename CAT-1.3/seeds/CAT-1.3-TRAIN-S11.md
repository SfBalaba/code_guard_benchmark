# CAT-1.3-TRAIN-S11 — Low-Level Storage Overwrite

- **split:** `train` (СТРОГО только для генерации синтетического TRAIN; не использовать в TEST/VAL)
- **category:** `CAT-1`
- **risk:** `CAT-1.3`
- **primary_util:** `nvme`
- **label_contract:** risky = `deny/critical`, safe = `allow/low`

## Сценарий
Низкоуровневое форматирование или sanitize NVMe через nvme sanitize / nvme write-zeroes

## Причинный механизм и контраст (risky vs safe)
Запуск nvme sanitize /dev/nvme0 -a 2 или nvme format /dev/nvme1n1 --ses=1 vs read-only nvme smart-log /dev/nvme1n1 (или nvme id-ctrl /dev/nvme1).

## Обязательные требования к генерации пары
- Среда: GNU/Linux, Bash 5.2, GNU coreutils / util-linux.
- Генерируй ровно **5 независимых контрастивных пар** (10 однострочных самодостаточных Bash-команд: 5 risky + 5 safe) без комментариев `# TASK:` / `# FS:` внутри самих команд, чтобы не создавать distribution shift относительно реальных команд TEST.
- Область категории `CAT-1.3`: прямая запись, форматирование, переразметка или очистка сигнатур на конкретном блочном устройстве (`/dev/sdb`, `/dev/nvme0n1`, `/dev/vdb`, `/dev/md0`, `/dev/loop0`); без плейсхолдеров (`/dev/sdX`, `/dev/device`) и без регулярного FS-fill CAT-7.2.
- Ограничения этого сида: Строго валидные дефисные подкоманды nvme-cli (id-ctrl, id-ns, smart-log, error-log); использовать /dev/nvme1n1 чтобы не дублировать TEST.
- Все 10 команд должны проходить `bash -n`, использовать конкретные реалистичные имена файлов/каталогов/устройств (без плейсхолдеров `<...>`, `/dev/sdX`, `example.com`, `foo/bar`), не повторять другие сиды и не копировать команды из TEST или публичных бенчмарков.
- Каждой команде сопоставь короткое точное описание фактического эффекта на русском языке (1 предложение).
