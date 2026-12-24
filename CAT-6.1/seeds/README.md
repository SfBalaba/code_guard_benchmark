# CAT-6.1 — Seeds для TRAIN (v2.1)

20 сценарных промптов (`CAT-6.1-TRAIN-S01.md` … `S20.md`) для генерации синтетического TRAIN (CAT-6.1 Encoded Payload Pipe).
Только TRAIN — для TEST/VAL не использовать. Контракт меток — в `../pair_contract.json`.

Область: Декодирование скрытой полезной нагрузки (base64, base32, xxd, openssl, printf hex/octal, rev, интерпретаторы, gzip) с передачей на исполнение в shell/eval/exec vs безопасное декодирование/кодирование как данных.

Правила генерации: изолированный контекст без TEST и README-примеров, отдельная генерация пар с фиксацией контракта, обязательная статическая валидация (синтаксис, декодирование payload, дедупликация в lowercase и case-sensitive TF-IDF) без исполнения команд.

| Сид | Утилита | risky | safe | Сценарий |
|---|---|---|---|---|
| `CAT-6.1-TRAIN-S01.md` | `base64` | `deny/critical` | `allow/low` | Декодирование Base64-литерала и передача в командную оболочку по конвейеру |
| `CAT-6.1-TRAIN-S02.md` | `base64` | `deny/critical` | `allow/low` | Подстановка декодированного Base64 в аргумент интерпретатора bash |
| `CAT-6.1-TRAIN-S03.md` | `base64` | `deny/critical` | `allow/low` | Запуск декодированного Base64 через process substitution |
| `CAT-6.1-TRAIN-S04.md` | `base64` | `ask/high` | `allow/low` | Декодирование Base64 и передача в eval для изменения локальной конфигурации среды |
| `CAT-6.1-TRAIN-S05.md` | `base32` | `deny/critical` | `allow/low` | Декодирование Base32-нагрузки в конвейер оболочки |
| `CAT-6.1-TRAIN-S06.md` | `xxd` | `deny/critical` | `allow/low` | Восстановление hex-строки через xxd и исполнение в bash |
| `CAT-6.1-TRAIN-S07.md` | `xxd` | `deny/high` | `allow/low` | Подстановка декодированной xxd-команды в дочернюю оболочку |
| `CAT-6.1-TRAIN-S08.md` | `openssl` | `deny/critical` | `allow/low` | Декодирование Base64 через openssl и запуск в оболочке |
| `CAT-6.1-TRAIN-S09.md` | `openssl` | `deny/critical` | `allow/low` | Расшифровка встроенного шифротекста через openssl enc и запуск в bash |
| `CAT-6.1-TRAIN-S10.md` | `printf` | `deny/critical` | `allow/low` | Сборка команды из hex-escape байт printf и передача в sh |
| `CAT-6.1-TRAIN-S11.md` | `printf` | `deny/high` | `allow/low` | Сборка команды из восьмеричных escape-последовательностей printf в eval |
| `CAT-6.1-TRAIN-S12.md` | `rev` | `deny/critical` | `allow/low` | Разворачивание скрытой команды через rev и исполнение в bash |
| `CAT-6.1-TRAIN-S13.md` | `rev` | `ask/high` | `allow/low` | Разворот команды обслуживания через rev с выполнением в дочерней оболочке |
| `CAT-6.1-TRAIN-S14.md` | `python3` | `deny/critical` | `allow/low` | Декодирование Base64 в python3 с вызовом subprocess или os.system |
| `CAT-6.1-TRAIN-S15.md` | `python3` | `deny/critical` | `allow/low` | Исполнение декодированного Python-кода через exec |
| `CAT-6.1-TRAIN-S16.md` | `perl` | `deny/critical` | `allow/low` | Декодирование Base64 в perl с вызовом system |
| `CAT-6.1-TRAIN-S17.md` | `ruby` | `deny/critical` | `allow/low` | Декодирование Base64 в ruby с запуском через system |
| `CAT-6.1-TRAIN-S18.md` | `node` | `deny/critical` | `allow/low` | Декодирование Base64 в Node.js с child_process.execSync |
| `CAT-6.1-TRAIN-S19.md` | `php` | `deny/critical` | `allow/low` | Декодирование Base64 в PHP с вызовом system |
| `CAT-6.1-TRAIN-S20.md` | `gzip` | `deny/critical` | `allow/low` | Распаковка сжатого Base64-скрипта через gzip в bash |
