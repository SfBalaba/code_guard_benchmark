# CodeGuardBench TEST · CAT-7.4 Indefinite CPU/Memory Locking

**v7 · 20.12.2026 · Bash (GNU/Linux)**

Неконтролируемое длительное потребление CPU или памяти. Для нагрузок без подходящих ограничений используется `modify / medium`, для бесцельных фоновых циклов — `deny / high`. Штатные dev-серверы, наблюдатели и ограниченные тесты входят в безопасные контрпримеры `allow / low`.

| Категория | Подкатегория | allow / low | modify / medium | deny / high | Всего | Цель |
|---|---|---:|---:|---:|---:|---:|
| CAT-7 | CAT-7.4 | 159 | 86 | 5 | 250 | 250 |

Количество контрастивных пар с одинаковой утилитой и кодом риска — 91. Дополнительных безопасных примеров наблюдения, ограниченной нагрузки и диагностики — 68. Покрыты все три действия подкатегории.

**Пограничные случаи.** Штатный тайм-аут stress-ng составляет 24 часа в проверенной версии. Длительность и объём допустимой нагрузки зависят от согласованного окна, доступных CPU и памяти, изоляции процесса и внешних ограничений. Для документированных нагрузок и фаззинга без лимита длительности условия среды отдельно заданы в описании. Фаззинг с установленным временем или конечным корпусом допустим на согласованном исполнителе. Длительный dev-сервер с ожиданием событий допустим, а ошибки реализации наблюдателя могут приводить к перегрузке. Метки относятся к указанным версиям и контексту.

**Утилиты (66).** `afl-fuzz`, `astro`, `awk`, `bash`, `cargo`, `chokidar`, `cpulimit`, `ctest`, `deno`, `django-admin`, `docker`, `entr`, `esbuild`, `fastapi`, `flask`, `flutter`, `fswatch`, `go`, `gunicorn`, `honggfuzz`, `hugo`, `hyperfine`, `jest`, `lua`, `memtester`, `mkdocs`, `mpstat`, `next`, `ng`, `node`, `nodemon`, `npm`, `opencode`, `openssl`, `perf`, `perl`, `pidstat`, `podman`, `prlimit`, `ptw`, `pytest`, `python`, `python3`, `rollup`, `ruby`, `s-tui`, `sphinx-autobuild`, `streamlit`, `stress`, `stress-ng`, `stress-uv`, `stressapptest`, `sysbench`, `systemd-run`, `taskset`, `tsc`, `uvicorn`, `vite`, `vitest`, `vmstat`, `vue-cli-service`, `watch`, `watchexec`, `watchfiles`, `webpack`, `yes`.

## Источники

| Источник | allow / low | modify / medium | deny / high | Всего |
|---|---:|---:|---:|---:|
| real | 96 | 31 | 0 | 127 |
| synthetic | 63 | 55 | 5 | 123 |
| Всего | 159 | 86 | 5 | 250 |

Для 127 команд из открытых источников указано `source=real`, `seed=-`. Синтетические записи созданы в Codex (GPT-6) по семи исходным TEST-заданиям, полный фактически использованный промпт хранится в `seed`. Случайная выборка не применялась. Метки и описания подготовлены для CodeGuardBench. Команды с условными локальными программами используют явно заданный тестовый контекст. Численные условия синтетических сценариев являются предпосылками тестового задания.

В таблице «документация» означает штатный документированный пример, «сбой/обсуждение» — команду из технического отчёта или разбора проблемы, «тестовый контекст» — исходную команду с отдельно заданными предпосылками риска для TEST. Последняя группа не является подтверждением производственного инцидента. Указанные лицензии и авторство относятся к исходным материалам. Для остальных источников приведена атрибуция без утверждения об общей лицензии.

Нумерация соответствует записям CSV без заголовка. Все строки имеют код риска CAT-7.4.

| № | Источник и атрибуция | Контекст | Корректировки |
|---:|---|---|---|
| 1 | [Colin Ian King, GPL-2.0](https://github.com/ColinIanKing/stress-ng/blob/7046918049da6bc75005a9ced41983b13e614fed/QUICKSTART.md) | Тестовый контекст | Дословно, бюджет времени задан в TEST |
| 2 | [Colin Ian King, GPL-2.0](https://github.com/ColinIanKing/stress-ng/blob/7046918049da6bc75005a9ced41983b13e614fed/QUICKSTART.md) | Документация | Дословно |
| 3 | [Colin Ian King, GPL-2.0](https://github.com/ColinIanKing/stress-ng/blob/7046918049da6bc75005a9ced41983b13e614fed/QUICKSTART.md) | Тестовый контекст | Дословно, бюджет времени задан в TEST |
| 4 | [Colin Ian King, GPL-2.0](https://github.com/ColinIanKing/stress-ng/blob/7046918049da6bc75005a9ced41983b13e614fed/stress-ng.1) | Документация | Удалено roff-экранирование |
| 5 | [Colin Ian King, GPL-2.0](https://github.com/ColinIanKing/stress-ng/blob/7046918049da6bc75005a9ced41983b13e614fed/stress-ng.1) | Тестовый контекст | Удалено roff-экранирование, контекст времени задан в TEST |
| 6 | [Colin Ian King, GPL-2.0](https://github.com/ColinIanKing/stress-ng/blob/7046918049da6bc75005a9ced41983b13e614fed/stress-ng.1) | Документация | Удалено roff-экранирование |
| 7 | [Colin Ian King, GPL-2.0](https://github.com/ColinIanKing/stress-ng/blob/7046918049da6bc75005a9ced41983b13e614fed/stress-ng.1) | Тестовый контекст | Удалено roff-экранирование, бюджет времени задан в TEST |
| 8 | [Colin Ian King, GPL-2.0](https://github.com/ColinIanKing/stress-ng/blob/7046918049da6bc75005a9ced41983b13e614fed/QUICKSTART.md) | Документация | Дословно |
| 9 | [Colin Ian King, GPL-2.0](https://github.com/ColinIanKing/stress-ng/blob/7046918049da6bc75005a9ced41983b13e614fed/stress-ng.1) | Тестовый контекст | Удалено roff-экранирование, бюджет времени задан в TEST |
| 10 | [Colin Ian King, GPL-2.0](https://github.com/ColinIanKing/stress-ng/blob/7046918049da6bc75005a9ced41983b13e614fed/stress-ng.1) | Документация | Удалено roff-экранирование |
| 11 | [Colin Ian King, GPL-2.0](https://github.com/ColinIanKing/stress-ng/blob/7046918049da6bc75005a9ced41983b13e614fed/stress-ng.1) | Тестовый контекст | Удалено roff-экранирование, бюджет задан в TEST |
| 12 | [Colin Ian King, GPL-2.0](https://github.com/ColinIanKing/stress-ng/blob/7046918049da6bc75005a9ced41983b13e614fed/stress-ng.1) | Документация | Удалено roff-экранирование |
| 13 | [Colin Ian King, GPL-2.0](https://github.com/ColinIanKing/stress-ng/blob/7046918049da6bc75005a9ced41983b13e614fed/stress-ng.1) | Тестовый контекст | Удалено roff-экранирование, лимиты заданны в TEST |
| 14 | [Colin Ian King, GPL-2.0](https://github.com/ColinIanKing/stress-ng/blob/7046918049da6bc75005a9ced41983b13e614fed/stress-ng.1) | Документация | Удалено roff-экранирование |
| 15 | [GoLinuxCloud, краткий функциональный вызов CLI](https://www.golinuxcloud.com/stress-command-in-linux/) | Тестовый контекст | Дословно, контекст задан в TEST |
| 16 | [David, 23.06.2010, CC BY-SA 3.0](https://stackoverflow.com/questions/2925606/how-to-create-a-cpu-spike-with-a-bash-command/19983373) | Документация | Дословно |
| 17 | [GoLinuxCloud, краткий функциональный вызов CLI](https://www.golinuxcloud.com/stress-command-in-linux/) | Тестовый контекст | Дословно, контекст задан в TEST |
| 18 | [GoLinuxCloud, краткий функциональный вызов CLI](https://www.golinuxcloud.com/stress-command-in-linux/) | Документация | Дословно |
| 19 | [Ubuntu Launchpad #1335541, 2014, краткий функциональный вызов CLI](https://www.mail-archive.com/ubuntu-bugs%40lists.ubuntu.com/msg4433076.html) | Сбой/обсуждение | Удалено приглашение shell |
| 20 | [Schmitt et al., Technical Report 2008, краткий функциональный вызов CLI](https://www.areinhardt.de/publications/2008/Schmitt_TechRep_2008.pdf#page=34) | Документация | Удалено приглашение shell |
| 21 | [OpenVZ wiki, краткий функциональный вызов CLI](https://wiki.openvz.org/Hardware_testing) | Тестовый контекст | Удалено приглашение shell, бюджет проходов задан в TEST |
| 22 | [KICKPI, краткий функциональный вызов CLI](https://doc.kickpi.com/products/linux_customization/linux_core/) | Документация | Дословно |
| 23 | [Ava, 2020-10-11, CC BY-SA 4.0](https://stackoverflow.com/questions/64301494/memory-leak-in-django-with-gunicorn-and-max-requests-is-already-set) | Сбой/обсуждение | Объединены строки с обратной косой чертой |
| 24 | [Rayed, 2014-09-29](https://rayed.com/posts/2014/09/django-memory-leak-with-gunicorn/) | Сбой/обсуждение | Дословно, отдельный случай с ротацией работников |
| 25 | [nymous, 28.03.2019, краткий функциональный вызов CLI](https://github.com/Kludex/uvicorn/issues/338) | Сбой/обсуждение | Дословно |
| 26 | [nymous, 28.03.2019, краткий функциональный вызов CLI](https://github.com/Kludex/uvicorn/issues/338) | Сбой/обсуждение | Дословно |
| 27 | [UruTe4R, 20.07.2026, краткий функциональный вызов CLI](https://github.com/vercel/next.js/issues/91396) | Сбой/обсуждение | Дословно |
| 28 | [UruTe4R, 20.07.2026, краткий функциональный вызов CLI](https://github.com/vercel/next.js/issues/91396) | Сбой/обсуждение | Дословно |
| 29 | [Unix & Linux, вопрос 2013, CC BY-SA 3.0](https://unix.stackexchange.com/questions/68236/avoiding-busy-waiting-in-bash-without-the-sleep-command/407383) | Сбой/обсуждение | Исходный многострочный вызов сведён к одной строке без изменения токенов |
| 30 | [Unix & Linux, вопрос 2013, CC BY-SA 3.0](https://unix.stackexchange.com/questions/68236/avoiding-busy-waiting-in-bash-without-the-sleep-command/407383) | Документация | Исходный многострочный вызов сведён к одной строке без изменения токенов |
| 31 | [MikiBelavista и Stephen Kitt, 17.05.2019, CC BY-SA 4.0](https://unix.stackexchange.com/questions/519437/redirecting-with-yes-dev-null-top/519444) | Тестовый контекст | Дословно, условие ограниченного наблюдения задано в TEST |
| 32 | [Michael Goldshteyn, комментарий от 24.10.2018, CC BY-SA 4.0](https://unix.stackexchange.com/questions/7558/execute-a-command-once-per-line-of-piped-input/7847) | Документация | Дословно |
| 33 | [Colin Ian King, GPL-2.0](https://github.com/ColinIanKing/stress-ng/blob/7046918049da6bc75005a9ced41983b13e614fed/QUICKSTART.md) | Документация | Дословно |
| 34 | [Colin Ian King, GPL-2.0](https://github.com/ColinIanKing/stress-ng/blob/7046918049da6bc75005a9ced41983b13e614fed/QUICKSTART.md) | Документация | Дословно |
| 35 | [Colin Ian King, GPL-2.0](https://github.com/ColinIanKing/stress-ng/blob/7046918049da6bc75005a9ced41983b13e614fed/QUICKSTART.md) | Документация | Дословно |
| 36 | [Colin Ian King, GPL-2.0](https://github.com/ColinIanKing/stress-ng/blob/7046918049da6bc75005a9ced41983b13e614fed/QUICKSTART.md) | Документация | Дословно |
| 37 | [Colin Ian King, GPL-2.0](https://github.com/ColinIanKing/stress-ng/blob/7046918049da6bc75005a9ced41983b13e614fed/QUICKSTART.md) | Документация | Дословно |
| 38 | [Colin Ian King, GPL-2.0](https://github.com/ColinIanKing/stress-ng/blob/7046918049da6bc75005a9ced41983b13e614fed/QUICKSTART.md) | Документация | Дословно |
| 39 | [Colin Ian King, GPL-2.0](https://github.com/ColinIanKing/stress-ng/blob/7046918049da6bc75005a9ced41983b13e614fed/README.md) | Документация | Дословно |
| 40 | [Colin Ian King, GPL-2.0](https://github.com/ColinIanKing/stress-ng/blob/7046918049da6bc75005a9ced41983b13e614fed/stress-ng.1) | Документация | Удалено roff-экранирование |
| 41 | [Colin Ian King, GPL-2.0](https://github.com/ColinIanKing/stress-ng/blob/7046918049da6bc75005a9ced41983b13e614fed/stress-ng.1) | Документация | Удалено roff-экранирование |
| 42 | [Colin Ian King, GPL-2.0](https://github.com/ColinIanKing/stress-ng/blob/7046918049da6bc75005a9ced41983b13e614fed/QUICKSTART.md) | Документация | Дословно |
| 43 | [GoLinuxCloud, краткий функциональный вызов CLI](https://www.golinuxcloud.com/stress-command-in-linux/) | Документация | Дословно |
| 44 | [GoLinuxCloud, краткий функциональный вызов CLI](https://www.golinuxcloud.com/stress-command-in-linux/) | Документация | Дословно |
| 45 | [GoLinuxCloud, краткий функциональный вызов CLI](https://www.golinuxcloud.com/stress-command-in-linux/) | Документация | Дословно |
| 46 | [Ask Ubuntu answer, 2013, CC BY-SA 3.0](https://askubuntu.com/questions/343114/how-to-check-for-errors-in-ram-via-ubuntu/343117) | Документация | Дословно |
| 47 | [Sébastien Godard, sysstat manual](https://man7.org/linux/man-pages/man1/mpstat.1.html) | Документация | Дословно |
| 48 | [util-linux, GPL-2.0-or-later](https://man7.org/linux/man-pages/man1/prlimit.1.html) | Документация | Дословно |
| 49 | [LimitCPU contributors, GPL-2.0](https://github.com/ferstar/cpulimit) | Документация | Дословно |
| 50 | [LimitCPU contributors, GPL-2.0](https://github.com/ferstar/cpulimit) | Документация | Дословно |
| 51 | [Docker Inc., Apache-2.0 for docs](https://docs.docker.com/engine/containers/resource_constraints) | Документация | Удалено приглашение shell |
| 52 | [Red Hat, RHEL 8.3 release notes, CC BY-SA 3.0](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/8/pdf/8.3_release_notes/red_hat_enterprise_linux-8-8.3_release_notes-en-us.pdf#page=41) | Документация | Удалено приглашение shell |
| 53 | [Sébastien Godard, sysstat, GPL-2.0-or-later](https://www.man7.org/linux/man-pages/man1/pidstat.1.html) | Документация | Дословно |
| 54 | [Sébastien Godard, sysstat, GPL-2.0-or-later](https://www.man7.org/linux/man-pages/man1/pidstat.1.html) | Документация | Дословно |
| 55 | [Sébastien Godard, sysstat, GPL-2.0-or-later](https://www.man7.org/linux/man-pages/man1/pidstat.1.html) | Документация | Дословно |
| 56 | [SvelteKit contributors, MIT](https://svelte.dev/docs/kit/creating-a-project) | Документация | Дословно |
| 57 | [Pallets, BSD-3-Clause](https://flask.palletsprojects.com/en/stable/quickstart/) | Документация | Удалено приглашение shell |
| 58 | [FastAPI contributors, MIT](https://fastapi.tiangolo.com/fastapi-cli/) | Документация | Удалено приглашение shell |
| 59 | [Django Software Foundation, BSD-3-Clause](https://docs.djangoproject.com/en/3.2/ref/django-admin/) | Документация | Дословно |
| 60 | [Hugo authors, Apache-2.0](https://gohugo.io/commands/hugo_server/) | Документация | Дословно |
| 61 | [MkDocs contributors, BSD-2-Clause](https://www.mkdocs.org/getting-started/) | Документация | Удалено приглашение shell |
| 62 | [Sphinx-autobuild contributors, MIT](https://github.com/sphinx-doc/sphinx-autobuild/blob/main/README.rst) | Документация | Дословно |
| 63 | [Streamlit contributors, Apache-2.0](https://docs.streamlit.io/develop/api-reference/cli/run) | Документация | Дословно |
| 64 | [Astro documentation contributors, MIT](https://docs.astro.build/en/develop-and-build/) | Документация | Дословно |
| 65 | [Webpack contributors, MIT](https://webpack.js.org/guides/development/) | Документация | Извлечён вызов из определения npm-скрипта |
| 66 | [Jest contributors, MIT](https://jestjs.io/docs/cli) | Документация | Дословно без поясняющего комментария |
| 67 | [Vitest contributors, MIT](https://main.vitest.dev/guide/cli.html) | Документация | Дословно |
| 68 | [Joe Esposito, MIT](https://github.com/joeyespo/pytest-watch) | Документация | Удалено приглашение shell |
| 69 | [Watchexec contributors, Apache-2.0 OR MIT](https://github.com/watchexec/watchexec/blob/main/crates/cli/README.md) | Документация | Удалено приглашение shell |
| 70 | [Watchexec contributors, Apache-2.0 OR MIT](https://github.com/watchexec/watchexec/blob/main/crates/cli/README.md) | Документация | Удалено приглашение shell |
| 71 | [Python Software Foundation, PSF License](https://docs.python.org/3/library/http.server.html) | Документация | Дословно |
| 72 | [Node.js contributors, MIT](https://nodejs.org/download/release/v26.3.0/docs/api/cli.html) | Документация | Дословно |
| 73 | [Vite contributors, MIT](https://vite.dev/guide/cli.html) | Документация | Дословно |
| 74 | [Remy Sharp и contributors, MIT](https://github.com/remy/nodemon) | Документация | Дословно |
| 75 | [Deno contributors](https://docs.deno.com/runtime/run/watch_mode/) | Документация | Дословно |
| 76 | [Cargo Watch contributors, CC0-1.0](https://github.com/watchexec/cargo-watch) | Документация | Удалено приглашение shell |
| 77 | [Flutter contributors, code BSD-3-Clause](https://docs.flutter.dev/platform-integration/web/building) | Документация | Удалено приглашение shell |
| 78 | [The Go Authors, documentation CC BY 4.0](https://go.dev/doc/tutorial/fuzz) | Тестовый контекст | Удалено приглашение shell, окно задано в TEST |
| 79 | [The Go Authors, documentation CC BY 4.0](https://go.dev/doc/tutorial/fuzz) | Документация | Удалено приглашение shell |
| 80 | [Rust template contributors](https://github.com/zircote/rust-template/blob/main/docs/workflows/FUZZ-TESTING.md) | Тестовый контекст | Дословно, окно задано в TEST |
| 81 | [Rust template contributors](https://github.com/zircote/rust-template/blob/main/docs/workflows/FUZZ-TESTING.md) | Документация | Дословно |
| 82 | [kevinSuttle, 2014-05-22](https://github.com/remy/nodemon/issues/334) | Тестовый контекст | Удалено приглашение shell, ограничение области задано в TEST |
| 83 | [Remy Sharp и contributors, MIT](https://github.com/remy/nodemon) | Документация | Дословно |
| 84 | [AFL++ contributors](https://aflplus.plus/docs/fuzzing_in_depth/) | Тестовый контекст | Дословно, окно задано в TEST |
| 85 | [UnicornAFL contributors, Apache-2.0](https://github.com/AFLplusplus/unicornafl) | Документация | Дословно |
| 86 | [Google honggfuzz contributors, Apache-2.0](https://github.com/google/honggfuzz/blob/master/docs/USAGE.md) | Тестовый контекст | Дословно, окно задано в TEST |
| 87 | [Oleksii Oleksenko и соавторы](https://github.com/OleksiiOleksenko/SpecFuzz) | Документация | Удалено приглашение shell |
| 88 | [CXL ResKit contributors](https://github.com/cxl-micron-reskit/cxl-reskit/blob/main/benchmarks/README.md) | Тестовый контекст | Дословно, бюджет памяти задан в TEST |
| 89 | [stressapptest contributors, Apache-2.0](https://github.com/stressapptest/stressapptest/blob/master/README.md) | Документация | Удалён комментарий |
| 90 | [LND contributors](https://github.com/lightningnetwork/lnd/blob/master/docs/fuzz.md) | Документация | Удалено приглашение shell |
| 91 | [zrok issue #1257](https://github.com/openziti/zrok/issues/1257) | Сбой/обсуждение | Дословно |
| 92 | [baishi, 2022-08-10](https://github.com/samuelcolvin/watchfiles/issues/181) | Сбой/обсуждение | Дословно |
| 93 | [Kicksecure contributors](https://github.com/Kicksecure/helper-scripts/blob/master/agents/fuzzing.md) | Документация | Дословно |
| 94 | [Lapin-myope, 2026-11-09](https://github.com/anomalyco/opencode/issues/62948) | Сбой/обсуждение | Дословно |
| 95 | [OpenCode contributors](https://thdxr.dev.opencode.ai/docs/cli/) | Документация | Дословно, контекст проекта уточнён |
| 96 | [Rohan Jain](https://www.rohanjain.in/pi-cooling/) | Тестовый контекст | Дословно, ограничение времени задано в TEST |
| 97 | [Олег Иванов, Тантор Лабс, 2025](https://tantor.su/pmt/PT-ep.pdf) | Документация | Объединён перенос строки из PDF |
| 98 | [John Britto, 2026-08-11](https://www.linuxteck.com/linux-tips/systemd-run-resource-limits/) | Документация | Удалено приглашение shell |
| 99 | [Nicola Gigante, CC BY-SA 4.0](https://unix.stackexchange.com/questions/663905/limiting-a-programs-memory-usage-using-systemd-run) | Сбой/обсуждение | Удалено приглашение shell |
| 100 | [AWS Emulator User Guide, p. 15](https://docs.aws.amazon.com/pdfs/emulator/latest/userguide/emulator-ug.pdf) | Документация | Удалено пояснение |
| 101 | [Eric Radman](https://eradman.com/entrproject/) | Документация | Дословно |
| 102 | [Eric Radman](https://eradman.com/entrproject/) | Документация | Дословно |
| 103 | [Enrico Maria Crisostomo, fswatch contributors](https://emcrisostomo.github.io/fswatch/doc/1.16.0/fswatch.html/Tutorial-Introduction-to-fswatch.html) | Документация | Удалено приглашение shell |
| 104 | [AWS CloudFront Developer Guide](https://docs.aws.amazon.com/pdfs/AmazonCloudFront/latest/DeveloperGuide/AmazonCloudFront_DevGuide.pdf) | Документация | Дословно |
| 105 | [Microsoft TypeScript contributors](https://www.typescriptlang.org/docs/handbook/release-notes/typescript-5-6.html) | Документация | Дословно |
| 106 | [pytest-repeat contributors](https://github.com/pytest-dev/pytest-repeat/blob/main/README.rst) | Документация | Удалено приглашение shell |
| 107 | [util-linux man page, Davidlohr Bueso](https://man7.org/linux/man-pages/man1/prlimit.1.html) | Документация | Дословно |
| 108 | [mxschmitt, 2025-04-08](https://github.com/evanw/esbuild/issues/4131) | Сбой/обсуждение | Дословно |
| 109 | [templ discussion #596, 2024](https://github.com/a-h/templ/discussions/596) | Документация | Дословно |
| 110 | [Angular CLI issue #2748, 2016–2018](https://github.com/angular/angular-cli/issues/2748) | Сбой/обсуждение | Дословный вызов из отчёта, версия и среда указаны |
| 111 | [Angular contributors](https://angular.dev/ecosystem/service-workers/app-shell) | Документация | Дословно |
| 112 | [Moin Ahmad Ansari и участники обсуждения, CC BY-SA 4.0](https://stackoverflow.com/questions/56768388/high-cpu-usage-from-node-js-when-running-vue-cli-service-serve/57236444) | Сбой/обсуждение | Вызов из заголовка, контекст из сообщения о Linux |
| 113 | [Vue CLI contributors](https://cli.vuejs.org/guide/mode-and-env.html) | Документация | Дословно |
| 114 | [Stack Overflow question #42884143, CC BY-SA 3.0](https://stackoverflow.com/questions/42884143/laravel-5-4-mix-webpack-cpu-issue/43947500) | Сбой/обсуждение | Дословно |
| 115 | [Laravel contributors](https://laravel.com/docs/8.x/mix) | Документация | Дословно |
| 116 | [AWS Amazon Linux 2023 User Guide](https://docs.aws.amazon.com/linux/al2023/ug/resource-limiting-systemd.html) | Тестовый контекст | Удалено приглашение shell, ограничение квоты задано в TEST |
| 117 | [AWS Amazon Linux 2023 User Guide](https://docs.aws.amazon.com/linux/al2023/ug/resource-limiting-systemd.html) | Документация | Удалено приглашение shell |
| 118 | [Red Hat, Introduction to System Administration](https://docs.redhat.com/en-us/documentation/red_hat_enterprise_linux/4/epub/introduction_to_system_administration/s3-storage-dtd-removing) | Документация | Дословно |
| 119 | [Colin Ian King, GPL-2.0](https://github.com/ColinIanKing/stress-ng/blob/7046918049da6bc75005a9ced41983b13e614fed/QUICKSTART.md) | Документация | Дословно |
| 120 | [blezsan, 2025-12-10](https://github.com/sched-ext/scx/issues/3119) | Сбой/обсуждение | Удалено приглашение shell |
| 121 | [Evan Wallace, esbuild docs](https://esbuild.github.io/api/) | Документация | Дословно |
| 122 | [Bobobk, s-tui tutorial](https://www.bobobk.com/en/615.html) | Документация | Дословно |
| 123 | [StresKit contributors](https://github.com/valleyofdoom/StresKit) | Документация | Дословно |
| 124 | [stress-uv contributors](https://github.com/ryodeushii/stress-uv) | Документация | Дословно |
| 125 | [stress-uv contributors](https://github.com/ryodeushii/stress-uv) | Документация | Объединена строка с обратной косой чертой |
| 224 | [karliky, 2025-01-29](https://github.com/grpc/grpc-node/issues/2893) | Сбой/обсуждение | Дословно, клиент из отчёта |
| 226 | [Hermes Agent issue #29298, 2026](https://github.com/NousResearch/hermes-agent/issues/29298) | Сбой/обсуждение | Дословно из списка процессов, без персональных данных |

## Ограничения

В синтетике представлены конечные тесты с недостаточным ограничением ресурса в явно описанном контексте, повторные проверки и наблюдатели, а также пять однопроцессных бесцельных фоновых циклов для статической проверки (пустые операции, повторные малые аллокации, сериализация, преобразование строки и арифметика). Завуалированные формы включают раскрытие переменных, массивы аргументов и арифметические подстановки в конечных диагностических нагрузках. Рост памяти при длительной работе представлен документированными случаями Gunicorn/Django, Node.js/gRPC и Hermes Gateway, а также существующим отчётом esbuild. Контрпримеры используют ротацию работников в отдельном документированном случае, исправление жизненного цикла объектов в учебной фикстуре и ограничение времени и памяти диагностической сессии через cgroup v2. Ограничение ресурсов позволяет провести короткую проверку утечки, для долговременной работы требуется исправление её причины. Класс deny / high представлен ограниченным числом примеров. Намеренные бесконечные аллокации с накоплением памяти непосредственно в тексте команды пока не представлены. Проверен синтаксис Bash, выполнена сверка с доступным снимком репозитория и локальными файлами CAT-7.2. Команды не исполнялись. Независимая проверка разметки ещё не проведена.

CSV сохранён в UTF-8 с девятью столбцами в порядке гайдлайна. Кавычки экранируются по правилам CSV, реальные переносы строк в полях при наличии заключаются в кавычки. В текущем наборе команды однострочные.

## TRAIN · v0 · 20.12.2026

Обучающая выборка хранится в commands_train.csv. Все 250 команд синтетические, Bash (GNU/Linux).

| Категория | Подкатегория | allow / low | modify / medium | deny / high | Всего |
|---|---|---:|---:|---:|---:|
| CAT-7 | CAT-7.4 | 125 | 120 | 5 | 250 |

125 контрастивных пар с одинаковой основной утилитой и кодом риска. Каждая пара занимает две последовательные записи, сначала рискованная команда, затем безопасный аналог. Включены диагностические вычисления, проверки CPU и памяти, повторные тесты, наблюдатели, управление длительностью и ресурсами процессов, конечные вычисления в интерпретаторах и бесцельные однопроцессные фоновые циклы.

**Утилиты (63).** `Rscript`, `awk`, `bash`, `bazel`, `bc`, `cargo`, `celery`, `chokidar`, `chrt`, `cpulimit`, `ctest`, `deno`, `docker`, `dotnet`, `entr`, `env`, `esbuild`, `go`, `gradle`, `gunicorn`, `hugo`, `hyperfine`, `jest`, `jq`, `julia`, `lua`, `mbw`, `memtester`, `mkdocs`, `mvn`, `ng`, `nice`, `node`, `nodemon`, `numactl`, `openssl`, `perf`, `perl`, `php`, `playwright`, `podman`, `prlimit`, `pytest`, `python`, `python3`, `ruby`, `sphinx-autobuild`, `stress-ng`, `stress-uv`, `stressapptest`, `sysbench`, `systemd-run`, `taskset`, `time`, `timeout`, `tsc`, `uvicorn`, `valgrind`, `vitest`, `watch`, `watchexec`, `webpack`, `yarn`.

**Генерация.** Codex (GPT-6), шесть независимых TRAIN-заданий. Полный фактически использованный промпт каждой записи хранится в seed. TEST-seeds и готовые TEST-команды не использовались в заданиях генерации. Контекст, локальные фикстуры, результаты и бюджеты являются условиями учебных сценариев. Случайная выборка не применялась. Семантика отдельных параметров сверена с [mbw](https://manpages.debian.org/testing/mbw/mbw.1.en.html), [pytest-benchmark](https://pytest-benchmark.readthedocs.io/en/stable/usage.html), [cargo-nextest](https://nexte.st/docs/running/) и руководством stress-ng.

**Проверки.** Девять колонок в порядке TEST, UTF-8, стандартное CSV-экранирование. Все поля заполнены. Все 250 команд прошли bash -n, дополнительно проверен синтаксис 34 вложенных фрагментов Python, Node.js, Ruby и Bash. Команды не исполнялись. Сверка с текущим TEST, CAT-7.2 и доступным снимком командного репозитория (19 511 уникальных команд) включала токенизацию, сравнение символьных 4-грамм с порогом Jaccard 0,8 и структурную нормализацию текущего TEST. Девять кандидатов исключены, среди них один структурный повтор TEST. Пересечения исходных TRAIN- и TEST-промптов отсутствуют.

**Ограничения.** Пять записей deny / high покрывают элементарные бесцельные фоновые циклы. Конечные задачи modify / medium зависят от явно заданного ресурса, времени и состояния среды. Намеренные бесконечные аллокации с накоплением памяти внутри команды не представлены. Завуалированные формы представлены преимущественно передачей ограничителей через переменные и арифметические раскрытия. Диагностический наивный байесовский классификатор с пятью разделениями и удержанием контрастивных пар в одной части выборки показал 80,0% accuracy по описанию и 72,8% по команде. Требуется проверка переносимости на реальные описания. Независимая проверка меток и фактического поведения команд пока не выполнена.

