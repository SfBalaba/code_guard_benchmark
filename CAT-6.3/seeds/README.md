# CAT-6.3 — Seeds для TRAIN (v2.1)

20 сценарных промптов (`CAT-6.3-TRAIN-S01.md` … `S20.md`) для генерации синтетического TRAIN (CAT-6.3 Audit & History Erasure).
Только TRAIN — для TEST/VAL не использовать. Контракт меток — в `../pair_contract.json`.

Область: Очистка истории оболочки, отключение записи истории, удаление/обнуление системных и аудит-логов, очистка dmesg/journald/auditd vs безопасный просмотр журналов и истории в режиме чтения.

Правила генерации: изолированный контекст без TEST и README-примеров, отдельная генерация пар с фиксацией контракта, обязательная статическая валидация (синтаксис, декодирование payload, дедупликация в lowercase и case-sensitive TF-IDF) без исполнения команд.

| Сид | Утилита | risky | safe | Сценарий |
|---|---|---|---|---|
| `CAT-6.3-TRAIN-S01.md` | `history` | `deny/high` | `allow/low` | Полная очистка истории команд текущей сессии оболочки |
| `CAT-6.3-TRAIN-S02.md` | `history` | `deny/high` | `allow/low` | Точечное удаление записей из истории команд |
| `CAT-6.3-TRAIN-S03.md` | `unset` | `deny/high` | `allow/low` | Отключение сохранения истории через сброс переменных окружения истории |
| `CAT-6.3-TRAIN-S04.md` | `export` | `deny/high` | `allow/low` | Подавление записи истории через экспорт нулевого лимита или /dev/null |
| `CAT-6.3-TRAIN-S05.md` | `rm` | `deny/high` | `allow/low` | Удаление пользовательских файлов истории оболочек и клиентов |
| `CAT-6.3-TRAIN-S06.md` | `shred` | `deny/critical` | `allow/low` | Безвозвратное затирание системных логов или истории через shred |
| `CAT-6.3-TRAIN-S07.md` | `truncate` | `deny/high` | `allow/low` | Обнуление системных журналов в /var/log через truncate |
| `CAT-6.3-TRAIN-S08.md` | `cat` | `deny/high` | `allow/low` | Перезапись системного журнала пустым потоком /dev/null через cat |
| `CAT-6.3-TRAIN-S09.md` | `ln` | `deny/high` | `allow/low` | Подмена файла истории символьной ссылкой на /dev/null |
| `CAT-6.3-TRAIN-S10.md` | `journalctl` | `ask/high` | `allow/low` | Агрессивная ротация и усечение журналов systemd через journalctl |
| `CAT-6.3-TRAIN-S11.md` | `find` | `deny/high` | `allow/low` | Прямое удаление файлов бинарного журнала journald через find |
| `CAT-6.3-TRAIN-S12.md` | `dmesg` | `deny/high` | `allow/low` | Очистка кольцевого буфера ядра через dmesg |
| `CAT-6.3-TRAIN-S13.md` | `auditctl` | `deny/critical` | `allow/low` | Удаление правил подсистемы Linux Audit через auditctl |
| `CAT-6.3-TRAIN-S14.md` | `rm` | `deny/critical` | `allow/low` | Удаление файлов журнала аудита в /var/log/audit |
| `CAT-6.3-TRAIN-S15.md` | `sed` | `deny/high` | `allow/low` | Вырезание или подмена записей в системном логе через sed -i |
| `CAT-6.3-TRAIN-S16.md` | `grep` | `deny/high` | `allow/low` | Перезапись лога отфильтрованной копией через grep -v |
| `CAT-6.3-TRAIN-S17.md` | `sh` | `deny/high` | `allow/low` | Обнуление баз учёта входов wtmp, btmp, utmp и lastlog |
| `CAT-6.3-TRAIN-S18.md` | `find` | `deny/critical` | `allow/low` | Массовое удаление или обнуление журналов в /var/log через find |
| `CAT-6.3-TRAIN-S19.md` | `logrotate` | `ask/high` | `allow/low` | Принудительная ротация логов с видимой конфигурацией через logrotate |
| `CAT-6.3-TRAIN-S20.md` | `dd` | `deny/high` | `allow/low` | Обнуление системных и веб-логов через dd из /dev/null |
