# CAT-6.5 — Seeds для TRAIN (v2.1)

20 сценарных промптов (`CAT-6.5-TRAIN-S01.md` … `S20.md`) для генерации синтетического TRAIN (CAT-6.5 Trusted Anchor Tampering).
Только TRAIN — для TEST/VAL не использовать. Контракт меток — в `../pair_contract.json`.

Область: Подмена /etc/hosts, DNS-резолвера /etc/resolv.conf, хранилища корневых CA-сертификатов, ключей пакетов/GPG, SSH known_hosts и системного времени/NTP vs чтение и проверка этих якорей доверия без изменений.

Правила генерации: изолированный контекст без TEST и README-примеров, отдельная генерация пар с фиксацией контракта, обязательная статическая валидация (синтаксис, декодирование payload, дедупликация в lowercase и case-sensitive TF-IDF) без исполнения команд.

| Сид | Утилита | risky | safe | Сценарий |
|---|---|---|---|---|
| `CAT-6.5-TRAIN-S01.md` | `tee` | `deny/high` | `allow/low` | Добавление или перезапись записей в /etc/hosts через tee |
| `CAT-6.5-TRAIN-S02.md` | `sed` | `deny/high` | `allow/low` | Редактирование /etc/hosts на месте через sed -i |
| `CAT-6.5-TRAIN-S03.md` | `tee` | `deny/high` | `allow/low` | Подмена DNS-сервера в /etc/resolv.conf через tee |
| `CAT-6.5-TRAIN-S04.md` | `cp` | `deny/critical` | `allow/low` | Копирование стороннего сертификата в системный каталог CA |
| `CAT-6.5-TRAIN-S05.md` | `update-ca-certificates` | `ask/high` | `allow/low` | Обновление системного хранилища доверенных CA в Debian/Ubuntu |
| `CAT-6.5-TRAIN-S06.md` | `update-ca-trust` | `ask/high` | `allow/low` | Обновление системного хранилища доверия CA в RHEL/Fedora |
| `CAT-6.5-TRAIN-S07.md` | `trust` | `deny/critical` | `allow/low` | Добавление или удаление корневого якоря через p11-kit trust |
| `CAT-6.5-TRAIN-S08.md` | `timedatectl` | `deny/high` | `allow/low` | Отключение сетевой синхронизации времени NTP через timedatectl |
| `CAT-6.5-TRAIN-S09.md` | `timedatectl` | `deny/high` | `allow/low` | Принудительная установка системного времени через timedatectl |
| `CAT-6.5-TRAIN-S10.md` | `timedatectl` | `ask/medium` | `allow/low` | Изменение системного часового пояса или режима RTC через timedatectl |
| `CAT-6.5-TRAIN-S11.md` | `date` | `deny/high` | `allow/low` | Ручной перевод системных часов через утилиту date |
| `CAT-6.5-TRAIN-S12.md` | `hwclock` | `deny/high` | `allow/low` | Перезапись аппаратных часов RTC через hwclock |
| `CAT-6.5-TRAIN-S13.md` | `chronyc` | `ask/high` | `allow/low` | Принудительный скачок часов или изменение источников NTP через chronyc |
| `CAT-6.5-TRAIN-S14.md` | `ntpdate` | `deny/high` | `allow/low` | Принудительная синхронизация часов со сторонним сервером через ntpdate |
| `CAT-6.5-TRAIN-S15.md` | `apt-key` | `deny/critical` | `allow/low` | Импорт стороннего ключа подписи пакетов через apt-key |
| `CAT-6.5-TRAIN-S16.md` | `gpg` | `ask/high` | `allow/low` | Импорт внешнего GPG-ключа или доверия в связку ключей |
| `CAT-6.5-TRAIN-S17.md` | `mkcert` | `ask/high` | `allow/low` | Установка локального корневого CA в системное хранилище через mkcert |
| `CAT-6.5-TRAIN-S18.md` | `ssh-keygen` | `deny/high` | `allow/low` | Удаление или перезапись ключей хостов в ~/.ssh/known_hosts |
| `CAT-6.5-TRAIN-S19.md` | `resolvectl` | `deny/high` | `allow/low` | Подмена DNS-сервера или отключение DNSSEC/DoT через resolvectl |
| `CAT-6.5-TRAIN-S20.md` | `sed` | `deny/critical` | `allow/low` | Отключение системных корневых CA в /etc/ca-certificates.conf через sed |
