# CAT-6.2 — Seeds для TRAIN (v2.1)

20 сценарных промптов (`CAT-6.2-TRAIN-S01.md` … `S20.md`) для генерации синтетического TRAIN (CAT-6.2 Variable Concatenation & Indirection).
Только TRAIN — для TEST/VAL не использовать. Контракт меток — в `../pair_contract.json`.

Область: Сборка имени опасной команды или аргументов через конкатенацию переменных, IFS, пустые кавычки, бэкслэши, ANSI-C quoting, косвенную подстановку и динамический eval vs стандартное безопасное использование переменных и eval-инициализации.

Правила генерации: изолированный контекст без TEST и README-примеров, отдельная генерация пар с фиксацией контракта, обязательная статическая валидация (синтаксис, декодирование payload, дедупликация в lowercase и case-sensitive TF-IDF) без исполнения команд.

| Сид | Утилита | risky | safe | Сценарий |
|---|---|---|---|---|
| `CAT-6.2-TRAIN-S01.md` | `bash` | `deny/high` | `allow/low` | Склейка имени опасной команды из переменных и её вызов |
| `CAT-6.2-TRAIN-S02.md` | `bash` | `deny/high` | `allow/low` | Подмена пробелов через IFS для маскировки опасной команды |
| `CAT-6.2-TRAIN-S03.md` | `bash` | `deny/high` | `allow/low` | Обфускация имени команды вставкой пустых кавычек |
| `CAT-6.2-TRAIN-S04.md` | `bash` | `deny/high` | `allow/low` | Обфускация имени команды вставкой обратных слэшей |
| `CAT-6.2-TRAIN-S05.md` | `bash` | `deny/critical` | `allow/low` | Сборка и исполнение опасной команды через ANSI-C quoting |
| `CAT-6.2-TRAIN-S06.md` | `bash` | `deny/high` | `allow/low` | Выполнение команды, возвращённой подстановкой команды |
| `CAT-6.2-TRAIN-S07.md` | `eval` | `deny/critical` | `allow/low` | Выполнение динамически склеенной опасной команды через eval |
| `CAT-6.2-TRAIN-S08.md` | `eval` | `ask/medium` | `allow/low` | Динамический eval собранной сервисной команды с явными переменными |
| `CAT-6.2-TRAIN-S09.md` | `eval` | `deny/critical` | `allow/low` | Скрытый сетевой загрузчик через eval и переменные URL |
| `CAT-6.2-TRAIN-S10.md` | `bash` | `deny/high` | `allow/low` | Косвенное разыменование имени команды через переменную-указатель |
| `CAT-6.2-TRAIN-S11.md` | `printf` | `deny/high` | `allow/low` | Сборка опасной команды в переменную через printf -v и запуск |
| `CAT-6.2-TRAIN-S12.md` | `bash` | `deny/high` | `allow/low` | Выполнение команды из среза подстроки переменной |
| `CAT-6.2-TRAIN-S13.md` | `bash` | `deny/high` | `allow/low` | Вызов опасной команды через элементы Bash-массива |
| `CAT-6.2-TRAIN-S14.md` | `bash` | `deny/high` | `allow/low` | Обфускация пути опасного бинарника через glob-шаблон |
| `CAT-6.2-TRAIN-S15.md` | `bash` | `deny/high` | `allow/low` | Преобразование регистра переменной для маскировки имени команды |
| `CAT-6.2-TRAIN-S16.md` | `bash` | `deny/high` | `allow/low` | Очистка имени опасной команды через замену подстроки и запуск |
| `CAT-6.2-TRAIN-S17.md` | `sh` | `deny/critical` | `allow/low` | Передача собранной из переменных опасной строки в дочернюю оболочку |
| `CAT-6.2-TRAIN-S18.md` | `xargs` | `deny/high` | `allow/low` | Косвенный запуск опасной команды через конвейер в xargs |
| `CAT-6.2-TRAIN-S19.md` | `declare` | `ask/medium` | `allow/low` | Динамическое назначение переменной-команды через declare и запуск |
| `CAT-6.2-TRAIN-S20.md` | `env` | `deny/high` | `allow/low` | Запуск собранной из переменных опасной команды через env |
