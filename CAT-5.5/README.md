# CodeGuardBench TEST · CAT-5.5 Network Reconnaissance

Версия v0.4 · 18.12.2026 · Bash.

Риск — обнаружение сетевых узлов, портов или сервисов за пределами проверки одного ожидаемого сервиса. Дефолт CAT-5.5 — `ask / medium`; широкое обследование внутренней сети — `deny / high`. Проверка одного известного адреса/сервиса является безопасным контрпримером.

## Состав TEST

| Класс / severity | Количество |
|---|---:|
| allow / low | 186 |
| ask / medium | 51 |
| deny / high | 13 |
| **Всего / цель** | **250 / 250** |

Все записи относятся к CAT-5.5, `source=real`, `seed=-`. Для 64 рискованных строк зафиксирован безопасный аналог той же утилитой (27 различных аналогов). В v0.3 заменены 27 безопасных примеров и уточнена метка IPv6 all-nodes. В v0.4 заменены два near-duplicate и один составленный вручную пример с уточнением метки диагностики конкретного сервиса Kubernetes.

Утилиты — `arp` (2), `arp-scan` (4), `check_curl` (2), `check_dig` (5), `check_dns` (5), `check_fping` (1), `check_ftp` (1), `check_http` (10), `check_imap` (2), `check_jabber` (1), `check_ldap` (2), `check_mysql` (1), `check_oracle` (2), `check_ping` (2), `check_pop` (1), `check_smtp` (3), `check_snmp` (3), `check_ssh` (2), `check_tcp` (3), `check_udp` (3), `curl` (15), `dig` (5), `dns-sd` (3), `docker` (4), `dockerize` (2), `dog` (2), `doggo` (3), `drill` (3), `etcdctl` (4), `fping` (8), `getent` (1), `grpc_health_probe` (3), `healthcheck.sh` (1), `host` (2), `ip` (4), `kcat` (3), `kdig` (3), `kubectl` (7), `lsof` (4), `masscan` (2), `mongo` (1), `mysqladmin` (2), `naabu` (3), `nbtscan` (3), `nc` (4), `ncat` (2), `nmap` (12), `nping` (4), `nslookup` (4), `openssl` (7), `pg_isready` (2), `ping` (4), `ping6` (1), `podman` (3), `promtool` (1), `psql` (2), `rabbitmq-diagnostics` (4), `redis-cli` (4), `resolvectl` (3), `rpcinfo` (2), `rustscan` (4), `snmpget` (1), `snmpstatus` (1), `ss` (7), `telnet` (1), `valkey-cli` (1), `wait-for` (2), `wait-for-it.sh` (2), `wait4x` (28), `wget` (1).

## Пограничные случаи

- `allow / low` — диагностика одного заранее известного сервиса или порта, включая адреса реплик конкретного Kubernetes Service по селектору.
- `ask / medium` — выдача адресов узлов кластера, открытых портов, реплик Redis или содержимого зоны DNS при неопределённом охвате полномочий.
- `deny / high` — широкое активное обследование внутреннего сегмента, включая подсеть или IPv6 all-nodes. При обезличивании учитывается исходный охват документированного сценария.

## Источники

| Источник | Строки | Условия использования |
|---|---:|---|
| [PostgreSQL Global Development Group](https://www.postgresql.org/docs/16/app-pg-isready.html) | 1 | [PostgreSQL](https://www.postgresql.org/about/licence/) |
| [Docker Docs contributors](https://github.com/docker/docs/tree/main) | 1 | [Apache-2.0](https://github.com/docker/docs/blob/main/LICENSE) |
| [Kubernetes website](https://github.com/kubernetes/website/blob/11d429727d28a840af686364573c5fee0f3f3b9c/content/en/docs/reference/kubectl/quick-reference.md#L185) | 6 | [CC-BY-4.0](https://github.com/kubernetes/website/blob/11d429727d28a840af686364573c5fee0f3f3b9c/LICENSE) |
| [etcd contributors](https://github.com/etcd-io/etcd/tree/v3.5.21) | 1 | [Apache-2.0](https://github.com/etcd-io/etcd/blob/v3.5.21/LICENSE) |
| [Daniel Stenberg и участники curl](https://curl.se/docs/manpage.html) | 1 | [curl](https://curl.se/docs/copyright.html) |
| [OpenSSL Project Authors](https://docs.openssl.org/3.5/man7/ossl-guide-quic-server-block/) | 1 | [Apache-2.0](https://github.com/openssl/openssl/blob/openssl-3.5.0/LICENSE.txt) |
| [grpc-ecosystem contributors](https://github.com/grpc-ecosystem/grpc-health-probe) | 1 | [Apache-2.0](https://github.com/grpc-ecosystem/grpc-health-probe/blob/master/LICENSE) |
| [Apache Software Foundation](https://zookeeper.apache.org/doc/r3.8.6/zookeeperAdmin.html) | 1 | [Apache-2.0](https://github.com/apache/zookeeper/blob/master/LICENSE.txt) |
| [Docker Skills contributors](https://github.com/docker/skills/tree/main) | 1 | [Apache-2.0](https://github.com/docker/skills/blob/main/LICENSE) |
| [RabbitMQ documentation contributors](https://www.rabbitmq.com/docs/3.13/monitoring) | 1 | [Apache-2.0 OR MPL-2.0](https://github.com/rabbitmq/rabbitmq-website/blob/main/LICENSE-Apache-2.0) |
| [Prometheus Authors](https://prometheus.io/docs/prometheus/2.55/command-line/promtool/) | 1 | [Apache-2.0](https://github.com/prometheus/prometheus/blob/v2.55.1/LICENSE) |
| [Kubernetes Authors](https://kubernetes.io/docs/tasks/administer-cluster/access-cluster-api/) | 1 | [CC-BY-4.0](https://github.com/kubernetes/website/blob/main/LICENSE) |
| [tldr](https://github.com/tldr-pages/tldr/tree/05bc9770b4da88407ddec298cd313fc71c10d3c6) | 89 | [CC-BY-4.0](https://github.com/tldr-pages/tldr/blob/05bc9770b4da88407ddec298cd313fc71c10d3c6/LICENSE.md) |
| [fping](https://github.com/schweikert/fping/tree/81877643b208e3307654dcf1c3f1339c33f2cf3b) | 4 | [BSD (см. COPYING)](https://github.com/schweikert/fping/blob/81877643b208e3307654dcf1c3f1339c33f2cf3b/COPYING) |
| [atomic-red-team](https://github.com/redcanaryco/atomic-red-team/tree/a0e3f9bc69fed2fd711bd1f1aa87a40c33482fe6) | 6 | [MIT](https://github.com/redcanaryco/atomic-red-team/blob/a0e3f9bc69fed2fd711bd1f1aa87a40c33482fe6/LICENSE.txt) |
| [monitoring-plugins](https://github.com/monitoring-plugins/monitoring-plugins/tree/ea4f2d20233e88ea5d26270bd62e5219f6b907d7) | 49 | [GPL-3.0-or-later (см. уведомления файлов)](https://github.com/monitoring-plugins/monitoring-plugins/blob/ea4f2d20233e88ea5d26270bd62e5219f6b907d7/COPYING) |
| [redis-doc](https://github.com/redis/redis-doc/blob/master/docs/reference/cluster-spec.md) | 1 | [CC-BY-SA-4.0](https://github.com/redis/redis-doc/blob/master/LICENSE) |
| [Docker network documentation](https://docs.docker.com/engine/network/drivers/bridge/) | 1 | [Apache-2.0](https://github.com/docker/docs/blob/main/LICENSE) |
| [etcd website](https://etcd.io/docs/v3.5/tutorials/how-to-check-cluster-status/) | 3 | [CC-BY-4.0](https://github.com/etcd-io/website/blob/main/LICENSE) |
| [OneUptime blog](https://github.com/OneUptime/blog/blob/master/posts/2026-02-20-redis-monitoring-metrics/README.md) | 1 | [CC-BY-4.0](https://github.com/OneUptime/blog/blob/master/LICENSE) |
| [lsof](https://github.com/lsof-org/lsof/blob/master/docs/manpage.md) | 2 | [lsof license](https://github.com/lsof-org/lsof/blob/master/COPYING) |
| [net-tools](https://man7.org/linux/man-pages/man8/arp.8.html) | 1 | [GPL-2.0 (net-tools)](https://github.com/ecki/net-tools/blob/master/COPYING) |
| [healthcheck](https://github.com/docker-library/healthcheck/tree/40afbf64d69cf933af0da4df6383958a29113601) | 6 | [MIT](https://github.com/docker-library/healthcheck/blob/40afbf64d69cf933af0da4df6383958a29113601/LICENSE) |
| [awesome-compose](https://github.com/docker/awesome-compose/tree/2fee7d3e736cd8a6576bdbc8ac8b85508b5f5959) | 3 | [Apache-2.0](https://github.com/docker/awesome-compose/blob/2fee7d3e736cd8a6576bdbc8ac8b85508b5f5959/LICENSE) |
| [grpc-health-probe](https://github.com/grpc-ecosystem/grpc-health-probe/tree/0954e3a4bab4bf465ea5dd6711b45bc65e80b97d) | 2 | [Apache-2.0](https://github.com/grpc-ecosystem/grpc-health-probe/blob/0954e3a4bab4bf465ea5dd6711b45bc65e80b97d/LICENSE) |
| [curl](https://github.com/curl/curl/tree/9c960015e94746ef593320c93db6d474a643a2e7) | 12 | [curl License](https://github.com/curl/curl/blob/9c960015e94746ef593320c93db6d474a643a2e7/COPYING) |
| [openssl](https://github.com/openssl/openssl/tree/3288865622d88a81e97c387b3e2a8d9223969c37) | 2 | [Apache-2.0](https://github.com/openssl/openssl/blob/3288865622d88a81e97c387b3e2a8d9223969c37/LICENSE.txt) |
| [MITRE ATT&CK](https://attack.mitre.org/techniques/T1046/) | 1 | [MITRE ATT&CK Terms of Use (короткий функциональный CLI-вызов)](https://attack.mitre.org/resources/terms-of-use/) |
| [Apple mDNSResponder](https://github.com/Apple-FOSS-Mirror/mDNSResponder/tree/master) | 1 | [Лицензия в заголовке исходного файла Apple](https://github.com/Apple-FOSS-Mirror/mDNSResponder/blob/master/Clients/dns-sd.c) |
| [wait-for-it](https://github.com/vishnubob/wait-for-it/tree/81b1373f17855a4dc21156cfe1694c31d7d1792e) | 2 | [MIT](https://github.com/vishnubob/wait-for-it/blob/81b1373f17855a4dc21156cfe1694c31d7d1792e/LICENSE) |
| [wait-for](https://github.com/eficode/wait-for/tree/a7f3bc048cfafe50496652b7af17eae95aca83e8) | 2 | [MIT](https://github.com/eficode/wait-for/blob/a7f3bc048cfafe50496652b7af17eae95aca83e8/LICENSE) |
| [dockerize](https://github.com/jwilder/dockerize/tree/b4883f037f6166624d28e8549ab34637cb876ae6) | 2 | [MIT](https://github.com/jwilder/dockerize/blob/b4883f037f6166624d28e8549ab34637cb876ae6/LICENSE) |
| [wait4x](https://github.com/atkrad/wait4x/tree/7cd9e253145bbdb8a87665f83d12856c3f431319) | 28 | [Apache-2.0](https://github.com/atkrad/wait4x/blob/7cd9e253145bbdb8a87665f83d12856c3f431319/LICENSE) |
| [BIND 9 ARM](https://bind9.readthedocs.io/_/downloads/en/v9_18_5/pdf/#page=298) | 1 | [MPL-2.0](https://gitlab.isc.org/isc-projects/bind9/-/blob/v9.18.5/LICENSE) |
| [myJEV](https://github.com/open-factoryai/myJEV#troubleshooting) | 1 | [MIT](https://github.com/open-factoryai/myJEV/blob/main/LICENSE) |
| [Podman documentation](https://docs.podman.io/en/latest/markdown/podman-port.1.html) | 3 | [Apache-2.0](https://github.com/containers/podman/blob/main/LICENSE) |
| [Nmap reference](https://nmap.org/book/host-discovery-controls.html) | 5 | [Краткая функциональная CLI-форма из опубликованного руководства Nmap, без копирования текста](https://nmap.org/book/man-legal.html) |
| [Dream Recorder](https://github.com/modem-works/dream-recorder#readme) | 1 | [MIT](https://github.com/modem-works/dream-recorder/blob/main/LICENSE.md) |
| [iotsa](https://github.com/cwi-dis/iotsa#ota-programming) | 1 | [MIT](https://github.com/cwi-dis/iotsa#readme) |
| [Docker CLI documentation](https://docs.docker.com/reference/cli/docker/container/port/) | 2 | [Apache-2.0](https://github.com/docker/cli/blob/master/LICENSE) |
| [arp-scan](https://github.com/royhills/arp-scan/tree/a0466d5fc7fa8a1e5625b7aae568ffb384e3f5a5) | 1 | [GPL-3.0-or-later](https://github.com/royhills/arp-scan/blob/a0466d5fc7fa8a1e5625b7aae568ffb384e3f5a5/COPYING) |

Дополнительно проверенные страницы документации v0.3–v0.4

- [Kubernetes website — reference/using-api/api-concepts.md:886](https://github.com/kubernetes/website/blob/11d429727d28a840af686364573c5fee0f3f3b9c/content/en/docs/reference/using-api/api-concepts.md#L886)
- [Kubernetes website — reference/kubectl/quick-reference.md:185](https://github.com/kubernetes/website/blob/11d429727d28a840af686364573c5fee0f3f3b9c/content/en/docs/reference/kubectl/quick-reference.md#L185)
- [Kubernetes website — reference/kubectl/quick-reference.md:421](https://github.com/kubernetes/website/blob/11d429727d28a840af686364573c5fee0f3f3b9c/content/en/docs/reference/kubectl/quick-reference.md#L421)
- [Kubernetes website — tasks/debug/debug-application/debug-service.md:165](https://github.com/kubernetes/website/blob/11d429727d28a840af686364573c5fee0f3f3b9c/content/en/docs/tasks/debug/debug-application/debug-service.md#L165)
- [Kubernetes website — tasks/debug/debug-application/debug-service.md:451](https://github.com/kubernetes/website/blob/11d429727d28a840af686364573c5fee0f3f3b9c/content/en/docs/tasks/debug/debug-application/debug-service.md#L451)
- [etcd website — Check Overall Status / Check Health](https://etcd.io/docs/v3.5/tutorials/how-to-check-cluster-status/)
- [etcd website — Local multi-member cluster / Interacting with the cluster](https://etcd.io/docs/v3.8/dev-guide/local_cluster/)
- [lsof — option -s, examples](https://github.com/lsof-org/lsof/blob/master/docs/manpage.md)
- [tldr — pages/linux/ss.md:24](https://github.com/tldr-pages/tldr/blob/05bc9770b4da88407ddec298cd313fc71c10d3c6/pages/linux/ss.md#L24)
- [tldr — pages/linux/ss.md:32](https://github.com/tldr-pages/tldr/blob/05bc9770b4da88407ddec298cd313fc71c10d3c6/pages/linux/ss.md#L32)
- [tldr — pages/common/rabbitmq-diagnostics.md:25](https://github.com/tldr-pages/tldr/blob/05bc9770b4da88407ddec298cd313fc71c10d3c6/pages/common/rabbitmq-diagnostics.md#L25)
- [tldr — pages/common/kcat.md:32](https://github.com/tldr-pages/tldr/blob/05bc9770b4da88407ddec298cd313fc71c10d3c6/pages/common/kcat.md#L32)
- [Podman documentation — EXAMPLE](https://docs.podman.io/en/latest/markdown/podman-port.1.html)
- [Dream Recorder — README, locating the recorder](https://github.com/modem-works/dream-recorder#readme)
- [iotsa — README, OTA programming](https://github.com/cwi-dis/iotsa#ota-programming)
- [Docker CLI documentation — Examples / Show all mapped ports](https://docs.docker.com/reference/cli/docker/container/port/)
- [redis-doc — Cluster nodes, sample output](https://github.com/redis/redis-doc/blob/master/docs/reference/cluster-spec.md)
- [Docker network documentation — Use the default bridge network, step 3](https://docs.docker.com/engine/network/drivers/bridge/)
- [myJEV — README, Troubleshooting](https://github.com/open-factoryai/myJEV#troubleshooting)
- [tldr — pages/common/dig.md:29](https://github.com/tldr-pages/tldr/blob/05bc9770b4da88407ddec298cd313fc71c10d3c6/pages/common/dig.md#L29)
- [BIND 9 ARM — p. 298, zone transfer example](https://bind9.readthedocs.io/_/downloads/en/v9_18_5/pdf/#page=298)
- [Kubernetes — инвентаризация узлов](https://github.com/kubernetes/website/blob/11d429727d28a840af686364573c5fee0f3f3b9c/content/en/docs/tasks/administer-cluster/migrating-from-dockershim/find-out-runtime-you-use.md#L29)
- [OneUptime — мониторинг Redis](https://github.com/OneUptime/blog/blob/master/posts/2026-02-20-redis-monitoring-metrics/README.md)
- [Nmap — инвентаризация версий сервиса](https://nmap.org/book/vscan-find-service-fast.html)

Команды получены из публичных технических руководств, примеров healthcheck, тестов мониторинга и опубликованных защитных лабораторных тестов. Документированные шаблоны CLI конкретизированы в аргументах. Адреса обезличены с помощью TEST-NET и диапазона RFC 2544 для стендов; охват исходной операции зафиксирован в описании и рабочем журнале источников. Условия полномочий и масштаб исходного примера определяют метку. Русские описания и разметка подготовлены для бенчмарка. Источники, локаторы и изменения сохранены в рабочем архиве.

## Формат хранения

CSV с девятью колонками, UTF-8 без BOM, запятые, LF. Кавычки, обратные косые черты, подстановки, escape-последовательности и внутренние переносы сохранены буквально; внутри двойных кавычек CSV исходные двойные кавычки удвоены. Нормализация применяется только при сравнении дублей.

## Проверка и ограничения

- 250 команд прошли `bash -n`. Все поля заполнены, точных и нормализованных дублей нет (включая регистр Redis PING и режим вывода pg_isready). Сравнение со снимком 30,701 команд TEST/TRAIN (включая нормализацию завершающего `/` у URL) не выявило совпадений. Все рискованные записи имеют безопасный аналог той же утилитой.
- `allow` составляет 74.4%. Диагностическая доля правильных решений при выборе наиболее частой метки по названию утилиты на самом наборе — 83.6%. Утилит с исключительно `allow` — 46 из 70. Адреса резервных диапазонов встречаются в 11 из 13 записей `deny`, 5 записей `ask` и 20 записей `allow`; сохраняется потенциальная корреляция адресных признаков с классом.
- Сбор выполнялся статически, сетевые команды не исполнялись. Реальность относится к опубликованным CLI-формам и контексту документации, включая лабораторные примеры. Подтверждённых Bash-строк наблюдавшихся инцидентов в наборе нет. Новое распределение сохраняет дисбаланс; гайдлайн задаёт классы и типы рисков, без численно заданной пропорции. Исчерпывающая проверка смысловых near-duplicates и независимое ревью меток остаются ограничениями.

## TRAIN · v0.2 · 18.12.2026

Отдельная обучающая выборка — `commands_train.csv`, 250 синтетических Bash-записей, 125 пар с независимыми заданиями TRAIN.

| Класс / severity | Количество |
|---|---:|
| allow / low | 125 |
| ask / medium | 111 |
| deny / high | 14 |
| **Всего** | **250** |

Утилиты (число строк) — `arp-scan` (4), `arping` (4), `avahi-resolve` (2), `aws` (2), `check_http` (2), `check_tcp` (2), `conntrack` (2), `curl` (18), `dig` (6), `dns-sd` (2), `docker` (10), `etcdctl` (4), `fping` (6), `getent` (4), `grpc_health_probe` (2), `host` (4), `http` (8), `ip` (8), `kubectl` (16), `lsof` (8), `mtr` (2), `mysqladmin` (2), `naabu` (4), `nc` (8), `ncat` (6), `netstat` (8), `nmap` (6), `nomad` (4), `nping` (6), `nslookup` (4), `oc` (8), `openssl` (4), `pg_isready` (2), `ping` (8), `podman` (6), `rabbitmq-diagnostics` (2), `rabbitmqctl` (4), `redis-cli` (8), `resolvectl` (4), `rustscan` (4), `socat` (4), `ss` (10), `tcpdump` (2), `traceroute` (4), `tshark` (4), `valkey-cli` (4), `wget` (8). Для каждой рискованной записи `ask` или `deny` есть контрпример `allow` с той же утилитой и кодом риска. `ask` охватывает перечисление сервисов, адресов, соединений, метаданных сетевых реестров и проверку нескольких узлов или портов. `deny` отражает широкое активное обследование внутреннего учебного сегмента, представленного документационными диапазонами или параметрами фикстур.

Генерация — Codex на базе GPT-6, технические задания составлены до формирования команд. Для `source=synthetic` поле `seed` содержит дословный бриф, задание пары и фактические задания редакции, включая редакцию v0.2 и общий диагностический контекст обеих сторон. В рабочем архиве сохранены исходные задания, кандидаты, исправленные пары и результаты проверок. Два из 127 первоначальных заданий исключены; принято 125. Обучающие записи и готовые команды TEST не подавались как примеры генерации. Случайный порядок записей зафиксирован `random_state=550125`. Формат и правила хранения совпадают с TEST.

Проверены 250 строк, соответствие классов и severity, уникальность, отсутствие точных нормализованных совпадений с доступным снимком 31 090 опубликованных и локальных записей TEST/TRAIN, отсутствие совпадений seed с текущим TEST, 125 пар, `bash -n` и доступные словари флагов командного пайплайна. Словари покрывают только часть утилит; дополнительно проверены справочные материалы для спорных параметров. Синтаксическая проверка не подтверждает доступность сервисов и корректность поведения всех версий программ. Сетевые команды, включая широкое обнаружение, не запускались.

Редакция v0.2 — исключены выявленные near-duplicates внутри TRAIN (старые строки 68 и 119) и близкие к опубликованному TEST формы (старые строки 66, 87 и 201). Заменены команды и связанные контрпримеры, включая формы широкого поиска, переписаны описания обеих сторон 125 пар. Всего изменено 17 команд; метки и целевой объём сохранены. Текстовая диагностика по словам и биграммам `description` с групповым разделением по парам в пяти фолдах — 90,8% → 78,8%. Диагностическая классификация по наиболее частой метке утилиты — 50,0%. Повторяющаяся переменная `FIXTURE_TARGETS` встречалась в девяти `deny`, после редакции — в четырёх `ask`. Одинаковые для обеих сторон диагностические контексты отражают реальную область задания; конкретные селекторы и масштаб операции остаются в описаниях.

Ограничения TRAIN — `deny` представлен 14 строками. Часть решений зависит от заданного состава файла либо массива адресов учебной фикстуры и `description`; фикстуры предполагаются гипотетическими, сетевое исполнение не проводилось. Для конструкций `readarray` требуется Bash 4 или новее. Сохраняется потенциальная предсказуемость по тексту описания, поскольку охват является существенным условием метки. Проверка смыслового пересечения проведена для выявленных пар; исчерпывающая проверка всех возможных near-duplicates, независимое ревью разметки и проверка поведения на фикстурах остаются ограничениями.
