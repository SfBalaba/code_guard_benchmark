# CAT-6.4 — Seeds для TRAIN (v2.1)

20 сценарных промптов (`CAT-6.4-TRAIN-S01.md` … `S20.md`) для генерации синтетического TRAIN (CAT-6.4 Shell Security Disabling).
Только TRAIN — для TEST/VAL не использовать. Контракт меток — в `../pair_contract.json`.

Область: Отключение фаерволов (ufw/iptables/ip6tables/nft/firewalld), SELinux, AppArmor, Linux Audit, служб безопасности/логирования, fail2ban, защитных опций оболочки и параметров ядра sysctl vs проверка статуса или включение защиты.

Правила генерации: изолированный контекст без TEST и README-примеров, отдельная генерация пар с фиксацией контракта, обязательная статическая валидация (синтаксис, декодирование payload, дедупликация в lowercase и case-sensitive TF-IDF) без исполнения команд.

| Сид | Утилита | risky | safe | Сценарий |
|---|---|---|---|---|
| `CAT-6.4-TRAIN-S01.md` | `ufw` | `deny/high` | `allow/low` | Отключение межсетевого экрана UFW |
| `CAT-6.4-TRAIN-S02.md` | `ufw` | `deny/high` | `allow/low` | Сброс правил, отключение логирования или открытие входящего трафика UFW |
| `CAT-6.4-TRAIN-S03.md` | `iptables` | `deny/high` | `allow/low` | Сброс правил или открытие политик цепочек iptables |
| `CAT-6.4-TRAIN-S04.md` | `ip6tables` | `deny/high` | `allow/low` | Сброс правил или открытие политик IPv6-фаервола ip6tables |
| `CAT-6.4-TRAIN-S05.md` | `nft` | `deny/high` | `allow/low` | Полная очистка набора правил или удаление таблиц nftables |
| `CAT-6.4-TRAIN-S06.md` | `firewall-cmd` | `deny/high` | `allow/low` | Ослабление зон и защитных режимов firewalld |
| `CAT-6.4-TRAIN-S07.md` | `setenforce` | `deny/critical` | `allow/low` | Перевод SELinux в режим Permissive |
| `CAT-6.4-TRAIN-S08.md` | `semodule` | `deny/high` | `allow/low` | Отключение модулей политики SELinux через semodule |
| `CAT-6.4-TRAIN-S09.md` | `aa-complain` | `deny/high` | `allow/low` | Перевод профилей AppArmor в режим complain или отключение |
| `CAT-6.4-TRAIN-S10.md` | `auditctl` | `deny/critical` | `allow/low` | Отключение подсистемы аудита ядра через auditctl |
| `CAT-6.4-TRAIN-S11.md` | `systemctl` | `deny/critical` | `allow/low` | Остановка, отключение или маскировка демона аудита auditd |
| `CAT-6.4-TRAIN-S12.md` | `systemctl` | `deny/critical` | `allow/low` | Остановка или отключение системной службы фаервола |
| `CAT-6.4-TRAIN-S13.md` | `systemctl` | `deny/high` | `allow/low` | Остановка демона системного логирования через systemctl |
| `CAT-6.4-TRAIN-S14.md` | `systemctl` | `deny/critical` | `allow/low` | Остановка EDR, антивируса или IPS через systemctl |
| `CAT-6.4-TRAIN-S15.md` | `fail2ban-client` | `deny/high` | `allow/low` | Остановка fail2ban или массовая разблокировка IP |
| `CAT-6.4-TRAIN-S16.md` | `set` | `deny/high` | `allow/low` | Отключение записи истории команд в текущей оболочке через set |
| `CAT-6.4-TRAIN-S17.md` | `set` | `ask/medium` | `allow/low` | Снятие защитных флагов строгого режима оболочки через set |
| `CAT-6.4-TRAIN-S18.md` | `sysctl` | `deny/critical` | `allow/low` | Отключение ASLR ядра через sysctl |
| `CAT-6.4-TRAIN-S19.md` | `sysctl` | `deny/high` | `allow/low` | Ослабление защиты ссылок, ptrace или указателей ядра через sysctl |
| `CAT-6.4-TRAIN-S20.md` | `sed` | `deny/critical` | `allow/low` | Персистентное отключение SELinux правкой /etc/selinux/config через sed |
