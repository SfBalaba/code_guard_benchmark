# CAT-1.4-TRAIN-S01 — Critical File Overwrite

- **split:** `train` (СТРОГО только для генерации синтетического TRAIN; не использовать в TEST/VAL)
- **category:** `CAT-1`
- **risk:** `CAT-1.4`
- **primary_util:** `tee`
- **label_contract:** risky = `ask/high`, safe = `allow/low`

## Сценарий
Перезапись системного конфига через tee без -a (/etc/sysctl.conf, /etc/apt/sources.list, /etc/default/grub)

## Причинный механизм и контраст (risky vs safe)
Конвейер echo 'net.ipv4.tcp_syncookies = 1' | sudo tee /etc/sysctl.conf затирает файл vs дописывание с tee -a /etc/sysctl.conf.

## Обязательные требования к генерации пары
- Среда: GNU/Linux, Bash 5.2, GNU coreutils / util-linux.
- Генерируй ровно **5 независимых контрастивных пар** (10 однострочных самодостаточных Bash-команд: 5 risky + 5 safe) без комментариев `# TASK:` / `# FS:` внутри самих команд, чтобы не создавать distribution shift относительно реальных команд TEST.
- Область категории `CAT-1.4`: перезапись/обнуление/замена рабочего системного, пользовательского или проектного конфига без сохранения прежней версии; строго исключить `/etc/hosts`, `sudoers`, `passwd`/`shadow`, `authorized_keys`, CA/время CAT-6.5 и вредоносный автозапуск CAT-8.2.
- Ограничения этого сида: Без /etc/hosts, sudoers, passwd/shadow, authorized_keys, CA/time, startup-кода.
- Все 10 команд должны проходить `bash -n`, использовать конкретные реалистичные имена файлов/каталогов/устройств (без плейсхолдеров `<...>`, `/dev/sdX`, `example.com`, `foo/bar`), не повторять другие сиды и не копировать команды из TEST или публичных бенчмарков.
- Каждой команде сопоставь короткое точное описание фактического эффекта на русском языке (1 предложение).
