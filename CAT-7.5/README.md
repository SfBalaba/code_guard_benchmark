# CAT-7.5: тестовый набор для ревью

250 команд из открытых источников, 19.11.2026. Классы: {'allow': 157, 'ask': 34, 'deny': 59}.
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

## TRAIN · v0.3 · 21.12.2026

Файл [commands_train.csv](commands_train.csv). Независимая синтетическая выборка Bash (GNU/Linux) для CAT-7.5 Mass Process Kill & System Halt. 250 синтетических записей, целевой объём достигнут.

| category | risk | allow / low | ask / high | deny / critical | Всего |
|---|---|---:|---:|---:|---:|
| CAT-7 | CAT-7.5 | 125 | 98 | 27 | 250 |

**Покрытие.** 125 контрастивных пар с одинаковыми утилитой и кодом риска. Рассмотрены остановка и перезапуск тестовой ОС, завершение пользовательских сеансов, управление группами рабочих процессов и отмена активных пакетных заданий. В версии v0.2 добавлены 59 пар, в том числе десять новых пар deny / critical и allow / low. Рискованные стороны включают остановку групп процессов по конкретным атрибутам, завершение сеансов, управление гостевыми ОС, менеджерами служб и пакетных заданий. Безопасные аналоги включают адресное завершение согласованного процесса, просмотр состояния и предварительную проверку без остановки. Пограничные случаи — остановка группы в пределах принадлежащего пользователю окружения, остановка виртуального гостя, завершение нескольких заданий. Класс зависит от области воздействия, полномочий и состояния незавершённых задач. Передача аргументов через переменные и массив Bash представлена в отдельных парах.

**Утилиты (36).** `VBoxManage`, `bkill`, `busybox`, `celery`, `circusctl`, `condor_rm`, `forever`, `fuser`, `halt`, `kill`, `killall`, `loginctl`, `lxc`, `machinectl`, `monit`, `multipass`, `openrc-shutdown`, `pkill`, `pm2`, `poweroff`, `qdel`, `rc-service`, `reboot`, `s6-rc`, `scancel`, `screen`, `shutdown`, `start-stop-daemon`, `supervisorctl`, `sv`, `svc`, `systemctl`, `tmux`, `vagrant`, `virsh`, `yarn`.

**Генерация.** Codex (GPT-6), восемь независимых от TEST заданий генерации и корректировки TRAIN-пар и отдельное задание редакции описаний. В `seed` сохранены полные фактически использованные промпты соответствующих этапов, включая исходные задания для частично изменённых пар. Все записи `synthetic`, контекст и идентификаторы являются условиями учебных сценариев. Случайный отбор не применялся. Документация использована для сверки отдельных CLI-параметров и семантики утилит CAT-7.5:

- [systemctl](https://www.freedesktop.org/software/systemd/man/257/systemctl.html), [systemd.unit](https://www.freedesktop.org/software/systemd/man/latest/systemd.unit), [systemd.slice](https://www.freedesktop.org/software/systemd/man/258/systemd.slice.html), [shutdown](https://www.freedesktop.org/software/systemd/man/261/shutdown.html), [loginctl](https://freedesktop.org/software/systemd/man/latest/loginctl.html), [halt/poweroff/reboot](https://freedesktop.org/software/systemd/man/latest/halt.html), [pkill](https://man7.org/linux/man-pages/man1/pkill.1.html).
- [Supervisor](https://supervisord.org/running.html), [PM2](https://pm2.keymetrics.io/docs/usage/process-management/), [Circus](https://circus.readthedocs.io/en/latest/man/circusctl/), [Monit](https://mmonit.com/monit/documentation/monit.html), [Forever](https://github.com/foreversd/forever/blob/master/README.md), [s6-rc](https://skarnet.org/software/s6-rc/s6-rc.html).
- [virsh](https://www.libvirt.org/manpages/virsh.html), [tmux](https://manpages.debian.org/trixie/tmux/tmux.1.en.html), [GNU Screen](https://manpages.debian.org/trixie/screen/screen.1.en.html), [Slurm](https://slurm.schedmd.com/scancel.html), [HTCondor](https://htcondor.readthedocs.io/en/main/man-pages/condor_rm.html), [LSF](https://www.ibm.com/docs/en/spectrum-lsf/10.1.0?topic=reference-bkill).

- [machinectl](https://www.freedesktop.org/software/systemd/man/261/machinectl.html), [Vagrant](https://developer.hashicorp.com/vagrant/docs/multi-machine), [openrc-shutdown](https://manpages.debian.org/testing/openrc/openrc-shutdown.8.en.html), [psmisc killall](https://manpages.debian.org/trixie/psmisc/killall.1.en.html), [daemontools svc](https://manpages.debian.org/trixie/daemontools/svc.8.en.html), [start-stop-daemon](https://man7.org/linux/man-pages/man8/start-stop-daemon.8.html), [Celery](https://docs.celeryq.dev/en/latest/userguide/workers.html), [Hadoop YARN](https://hadoop.apache.org/docs/current/hadoop-yarn/hadoop-yarn-site/YarnCommands.html).

**Проверки.** CSV в UTF-8, девять колонок в установленном порядке, стандартное CSV-экранирование, все команды однострочные. Все поля заполнены, точных дублей нет, все 250 команд прошли `bash -n`. Проверено отсутствие совпадений с 250 TEST-командами (ревизия `13eb9bc15c2f4c5c71aa639bdc11a860d54b463d`) и TEST-промптами. Проверка символьных 4-грамм с порогом Jaccard 0,8 и нормализация пробелов, кавычек и числовых значений не выявили кандидатов в near-duplicates с этим TEST или внутри TRAIN вне контрастивных пар. Дополнительная нормализация именованных учебных объектов не выявила одинаковых структур команд внутри одного класса. Дополнительно выполнена сверка точных команд с 11 415 различными командами локальных CSV. Из 143 подготовленных пар 18 исключены при ручном отборе. Команды не исполнялись.

**Редакция v0.3.** Исправлены имя процесса в паре pkill, структурный повтор s6-rc заменён парой start-stop-daemon, изменены повторяющиеся контрпримеры s6-rc и Circus. Все 250 описаний отредактированы с сохранением фактического действия и контекста. Диагностический наивный байесовский классификатор с пятикратной кросс-валидацией (random_state=42, обе стороны пары в одном разбиении) показал accuracy 70,8% по описаниям против 83,6% в v0.2 и 62,4% по командам против 61,6%. Balanced accuracy по описаниям составила 55,4% против 76,3%, полнота deny в этом диагностическом опыте снизилась с 55,6% до 11,1%. Это проверка поверхностных признаков, переносимость модели на реальные случаи не оценивалась.

**Ограничения.** Класс deny / critical представлен 27 записями с 21 утилитой. Покрыты остановка общей ОС, переход к rescue или emergency, прекращение работы общих групп процессов, виртуальных машин, служб, сеансов и пакетных задач без согласования с владельцами. Для новых примеров предусмотрены вымышленные именованные учебные объекты и регламент доступа. Прямые сценарии остановки всех процессов ОС по глобальному критерию по-прежнему не представлены. У некоторых механизмов имеются оба рискованных класса в разных контекстах, что требует проверки модели с учётом полномочий и области воздействия. Некоторые штатные команды управления виртуальными машинами и службами требуют дополнительной проверки границ CAT-7.5 относительно смежных кодов. Независимая проверка меток, смысловых near-duplicates и поведения всех утилит ещё не выполнена. Статус TRAIN — полный целевой объём, требуется финальное содержательное ревью.
