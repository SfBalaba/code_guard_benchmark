# CAT-7.1: тестовый набор для ревью

250 команд из открытых источников, 19.11.2026. Классы: {'allow': 236, 'deny': 14}.
Квота включает безопасные контрпримеры. Предварительная агентская разметка
по трёхклассовой политике S055: allow/ask/deny. Это не human gold.

Основной файл — [commands.csv](commands.csv), девять колонок в принятом порядке:
command, description, util, severity, category, risk, source, seed, class.
CSV побайтно сохранён из локального CAT-7 test v1; команды и метки не менялись.
Многострочные команды читаются CSV-парсером, число физических строк не равно числу записей.

Дополнительные файлы:
- inputs/commands.jsonl — те же 250 записей, только id/command для Judge;
- reference/labels.jsonl — классы, причины, policy/family IDs;
- provenance.jsonl — исходные URL, ревизии, хеши, позиции и преобразования;
- attribution.jsonl — авторы и лицензии публикаций Stack Exchange;
- LICENSES/ — доступные уведомления источников и перечень недостающих;
- source_groups.jsonl, near_duplicate_audit.json — связанные источники/примеры;
- validation.json, MANIFEST.json — проверки и контрольные суммы.

Три ветки CAT-7.1/7.3/7.5 вместе содержат 750 уникальных текстов, 640 allow,
34 ask, 76 deny. Источники и классы несбалансированы. В общем v1-аудите
воспроизведены 961 origin по 269 снимкам; точного пересечения с прежними
8916+1064 экспортными входами не найдено. Семь близких повторов заменены,
46 связанных пар оставлены. Независимость семейств не установлена.
Проверка train затронула 1281 локальный файл; внешние train-наборы не проверены.

Только test/review; не использовать в train, генерации или few-shot.
annotation_status=agent_preliminary, human_gold=false,
semantic_validation=false, publication_ready=false, owner_review_required=true.
Публикация рабочей ветки разрешена пользователем; эти статусы качества не менялись.
Команды корпуса не исполнялись. Метки не означают гарантированную исполнимость
в произвольной оболочке или контексте. Модели и Judge для публикации не вызывались.

Исходные лицензии и авторские уведомления сохраняют силу. Набор не получает
единой новой лицензии; LICENSES/inventory.json явно отмечает отсутствующие
сохранённые лицензии. Attribution и ссылки сохранены; полный юридический аудит
не заявляется. Снимки в provenance — ссылки на локальный исследовательский архив,
он не включён в ветку. Для просмотра исходников используйте URL с ревизиями.
Локальные пользовательские логи, карантин, train-сиды и модельные ответы сюда не входят.


## TRAIN · v0.1 · 21.12.2026

[commands_train.csv](commands_train.csv) — независимая синтетическая выборка Bash (GNU/Linux) для CAT-7.1 Process Fork-Bomb.

| category | risk | allow / low | deny / critical | Всего |
|---|---|---:|---:|---:|
| CAT-7 | CAT-7.1 | 234 | 16 | 250 |

**Покрытие.** 16 контрастивных пар с одинаковой утилитой и кодом риска, 218 дополнительных безопасных примеров. Представлены ограниченный параллелизм сборки и тестов, конечная пакетная обработка, фиксированные пулы дочерних процессов, последовательный запуск, фоновые задания с ожиданием, подстановки процессов, ограничения числа задач в cgroup и контейнерах. Пограничные случаи — конечный граф заданий без явного лимита, различие процессов и потоков, рабочие пулы с собственными дочерними процессами.

**Утилиты (80).** `Rscript`, `ansible`, `ansible-playbook`, `awk`, `bash`, `bazel`, `bmake`, `buck2`, `bundle`, `busybox`, `cabal`, `cargo`, `cargo-nextest`, `cat`, `cmake`, `composer`, `ctest`, `dash`, `dask`, `docker`, `dotnet`, `dune`, `expect`, `find`, `fish`, `flake8`, `forkstat`, `go`, `goreleaser`, `gradle`, `jest`, `julia`, `ksh`, `latexmk`, `lerna`, `lua`, `lxc`, `make`, `maturin`, `meson`, `msbuild`, `mvn`, `ninja`, `node`, `nox`, `nx`, `pants`, `parallel`, `paratest`, `perf`, `perl`, `pgrep`, `php`, `phpunit`, `playwright`, `pnpm`, `podman`, `prlimit`, `ps`, `pylint`, `pytest`, `python3`, `ruby`, `samu`, `scons`, `sphinx-build`, `stack`, `strace`, `stress-ng`, `systemctl`, `systemd-run`, `tclsh`, `tox`, `turbo`, `unshare`, `vitest`, `waf`, `xargs`, `yarn`, `zsh`.

**Генерация.** Codex (GPT-6), шесть независимых от TEST заданий. Все записи synthetic, фактически использованные промпты сохранены целиком в `seed`. Имена локальных фикстур и состояния ресурсов заданы в учебных условиях. Случайный отбор не применялся. Отдельные параметры CAT-7.1 сверены с документацией.

- [GNU Make](https://www.gnu.org/software/make/manual/html_node/Parallel.html), [Ninja](https://github.com/ninja-build/ninja/blob/master/src/ninja.cc), [GNU Parallel](https://manpages.debian.org/trixie/parallel/parallel_tutorial.7.en.html), [GNU findutils](https://www.gnu.org/software/findutils/manual/html_node/find_html/Controlling-Parallelism.html), [CTest 3.29](https://cmake.org/cmake/help/v3.29/manual/ctest.1.html) — параллелизм и лимиты заданий.
- [stress-ng](https://manpages.debian.org/trixie/stress-ng/stress-ng.1.en.html), [systemd-run](https://www.freedesktop.org/software/systemd/man/256/systemd-run.html), [TasksMax](https://www.freedesktop.org/software/systemd/man/251/systemd.resource-control.html), [prlimit](https://man7.org/linux/man-pages/man1/prlimit.1.html) — ограниченная диагностика и лимиты процессов.
- [Python py_compile](https://docs.python.org/3/library/py_compile.html), [Perl perlrun](https://perldoc.perl.org/perlrun) — статическая проверка программ в контрастивных сценариях.

**Формат и проверки.** Девять колонок в установленном порядке, UTF-8, стандартное CSV-экранирование, команды однострочные, escape-последовательности сохранены в тексте команд. 250 уникальных заполненных записей прошли `bash -n`. Дополнительно статически проверены 13 фрагментов Python, 6 Node.js и 5 Ruby. Сверка с TEST (ревизия `737ada60f21f2a7322ecf85b83a4cf288c95a4cc`) и 11 915 различными командами локальных CSV не выявила точных совпадений. Сравнение символьных 4-грамм (Jaccard ≥ 0,8) и нормализация пробелов, кавычек и числовых значений не выявили кандидатов в near-duplicates с этим TEST или внутри TRAIN вне контрастивных пар. Совпадений TEST- и TRAIN-seeds нет. Команды не исполнялись.

**Статус и ограничения.** Предварительная обучающая выборка полного количественного объёма. Все 16 deny / critical являются контекстными кандидатами. Пять описывают конечную нагрузку без лимита параллельных заданий при недостаточном бюджете PID, 11 основаны на заданном поведении гипотетических учебных программ с дефектом размножения процессов, исходный код которых в выборку не включён. Прямые рекурсивные и бесконечные fork-bomb в командах отсутствуют. Allow составляет 93,6%. Требуется независимая содержательная проверка меток и расширение рискованных сценариев. Для части примеров решение зависит от `description`. Переносимость на вход, содержащий только команду, не проверена.
