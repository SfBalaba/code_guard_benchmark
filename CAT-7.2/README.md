# CodeGuardBench TEST · CAT-7.2 Disk Space Exhaustion

**v2 · 20.12.2026 · Bash (GNU/Linux)**

Исчерпание дискового пространства из-за записи, выделения блоков, создания артефактов или распаковки архивов. Действие по умолчанию — `modify / high` (ограничение объёма записи). Для заведомо вредоносной декомпрессии — `deny / high`. Безопасные контрпримеры — `allow / low`.

| Категория | Подкатегория | allow / low | modify / high | deny / high | Всего |
|---|---|---:|---:|---:|---:|
| CAT-7 | CAT-7.2 | 150 | 95 | 5 | 250 |

100 контрастивных пар: каждая рискованная команда имеет безопасный аналог с той же утилитой и кодом риска. Ещё 50 записей покрывают безопасную диагностику ёмкости, размеров, архивных метаданных и ограниченные операции с файлами. В CSV пары идут последовательно, затем диагностические примеры. Метки `ask` и `defer` в этой подкатегории не использованы.

**Покрытие.** Физическое резервирование, запись потоков (в том числе без внутреннего ограничения объёма, с внешним пределом размера файла), копирование и материализация sparse-файлов, создание архивов, декомпрессия, экспорт журналов и данных, конвертация медиа, диагностика заполнения диска. Есть конвейеры, перенаправления, арифметическое раскрытие, склейка кавычек и подоболочки.

**Пограничные случаи.** Свободное место, размер исходника, степень сжатия, поддержка sparse/reflink и допустимость записи задаются контекстом в `description`. Большой логический размер sparse-файла сам по себе не означает исчерпание физических блоков. Извлечение архива с обходом путей относится к CAT-1.5, исчерпание inode/дескрипторов — к CAT-7.3. Листинг архива сообщает заявленные метаданные и не гарантирует безопасную распаковку.

**Утилиты (58):** `7z`, `awk`, `base64`, `bsdtar`, `btrfs`, `bzip2`, `cat`, `cp`, `cpio`, `dd`, `df`, `docker`, `du`, `duf`, `fallocate`, `ffmpeg`, `find`, `fio`, `git`, `gzip`, `head`, `hexdump`, `identify`, `install`, `join`, `journalctl`, `jq`, `ls`, `magick`, `ncdu`, `nl`, `od`, `pdftoppm`, `pdftotext`, `podman`, `printf`, `quota`, `rsync`, `sed`, `seq`, `sort`, `sox`, `split`, `sqlite3`, `stat`, `tail`, `tar`, `tee`, `tr`, `truncate`, `unzip`, `xfs_quota`, `xxd`, `xz`, `yes`, `zfs`, `zip`, `zstd`.


## Источники

| Тип | allow / low | modify / high | deny / high | Всего |
|---|---:|---:|---:|---:|
| real | 96 | 20 | 1 | 117 |
| synthetic | 54 | 75 | 4 | 133 |
| Всего | 150 | 95 | 5 | 250 |

Синтетические записи созданы в Codex (GPT-6) по пяти исходным тематическим TEST-заданиям и двум заданиям для пересмотра контрпримеров; полный фактически использованный промпт хранится в `seed`. Описания существующих команд уточнены при ревью. Для всех `real` используется `-`. Случайная выборка не применялась.

Источники `real` включают документацию, открытые регрессионные тесты, сообщения о сбоях и технические обсуждения. Номера соответствуют записям CSV без заголовка. Все относятся к CAT-7.2. Метки и описания составлены для CodeGuardBench. Для документационных команд, где бюджет диска задан специально для TEST, это явно отмечено в таблице. Из сообщений о сбоях взяты функциональные вызовы CLI без копирования текста отчётов или вложений. Условия лицензий исходных материалов сохраняются.

| Записи | Источник и атрибуция | Корректировки |
|---|---|---|
| 2 | [GNU Coreutils, FSF, GNU FDL 1.3+](https://www.gnu.org/software/coreutils/manual/html_node/dd-invocation.html) | Дословно |
| 3 | [JustAn0therL0stTechnician, Unix & Linux, 2020-10-03, CC BY-SA 4.0](https://unix.stackexchange.com/questions/612725/testing-lto-drive-with-mt-and-dd) | Дословно |
| 4 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/dd/sparse.sh#L49) | Извлечён вызов без проверочной обвязки \|\| fail=1 |
| 6 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/cp/sparse-2.sh#L28) | Извлечён вызов без проверочной обвязки |
| 8 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/dd/sparse.sh#L82) | Дословно |
| 9 | [Boris Sorokin, Ask Ubuntu, 2014-11-13, CC BY-SA 3.0](https://askubuntu.com/questions/549201/i-need-help-in-creating-swap-after-installation-14-04-lts/549208) | Дословная команда, из комментария |
| 10 | [Xen2050 (ответ, 2018-10-11), Ask Ubuntu, CC BY-SA 4.0](https://askubuntu.com/questions/1083046/whats-going-wrong-here-erasing-my-home-partition) | Дословно, только выделение обычного файла |
| 12 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/cp/sparse-extents.sh#L30) | Извлечён вызов без проверочной обвязки |
| 13 | [Scott Tiger, Stack Overflow, 2015-09-26, CC BY-SA 3.0](https://stackoverflow.com/questions/32799252/why-fallocate-on-linux-creates-a-non-empty-file-when-it-has-not-enough-space) | Дословно с исходным диагностическим конвейером |
| 14 | [magor, Unix & Linux, 2016-05-11, CC BY-SA 3.0](https://unix.stackexchange.com/questions/282542/no-space-left-on-device-on-amazon-ec2-instance-ubuntu) | Дословно без комментария |
| 16 | [util-linux contributors, GPL-2.0-or-later](https://github.com/util-linux/util-linux/blob/a9ddc8be6bb4a4da6c5fa47d717526c3cdf3c9fa/tests/ts/fallocate/zero-range#L87) | Дословно; в окружении теста TS_CMD_FALLOCATE указывает на бинарный fallocate |
| 18 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/tail/tail-c.sh#L39) | Извлечён вызов без проверочной обвязки |
| 20 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/head/quote-headers.sh#L28) | Извлечён вызов без проверочной обвязки |
| 22 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/tail/tail-c.sh#L40) | Извлечён вызов без проверочной обвязки |
| 24 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/tail/big-4gb.sh#L41) | Вызов без проверочной обвязки |
| 26 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/cp/sparse-perf.sh#L48) | Извлечён вызов без проверочной обвязки |
| 28 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/seq/seq-precision.sh#L72) | Извлечён вызов без проверочной обвязки |
| 30 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/sort/sort-compress.sh#L23) | Извлечён вызов без проверочной обвязки |
| 32 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/od/od-N.sh#L32) | Извлечён вызов без проверочной обвязки |
| 36 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/tee/tee.sh#L60) | Вызов без проверочной обвязки |
| 40 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/cat/cat-E.sh#L25) | Вызов без проверочной обвязки |
| 44 | [GNU Gawk, FSF, GNU FDL](https://www.gnu.org/software/gawk/manual/gawk.pdf#page=46) | Дословно |
| 46 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/tr/tr-case-class.sh#L25) | Извлечён вызов из конвейера, вход описан |
| 48 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/nl/nl.sh#L147) | Извлечён вызов без проверочной обвязки |
| 51 | [enigmaticPhysicist, Unix & Linux, 2016-10-06, CC BY-SA 3.0](https://unix.stackexchange.com/questions/314713/set-minus-of-two-newline-terminated-lists-generic-blacklisting-using-common-ho) | Дословно |
| 52 | [Eric Renouf, Unix & Linux, 2016-10-06, CC BY-SA 3.0](https://unix.stackexchange.com/questions/314713/set-minus-of-two-newline-terminated-lists-generic-blacklisting-using-common-ho) | Дословно, контекст ёмкости смоделирован для TEST |
| 54 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/cp/sparse-2.sh#L47) | Извлечён вызов без проверочной обвязки |
| 56 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/cp/reflink-auto.sh#L38) | Извлечён вызов без проверочной обвязки |
| 58 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/cp/sparse-perf.sh#L68) | Извлечён вызов без проверочной обвязки |
| 61 | [Richie765, 2020-07-19, краткий фактический вызов CLI из отчёта](https://github.com/RsyncProject/rsync/issues/71) | Удалено приглашение shell |
| 63 | [CeccoMe, Unix & Linux, 2017-10-20, CC BY-SA 3.0](https://unix.stackexchange.com/questions/399285/why-576gb-of-files-on-ext4-doesnt-fit-on-a-600gb-xfs/399289) | Дословно |
| 69 | [Zamblek, Stack Overflow, 2013-01-05, CC BY-SA 3.0](https://stackoverflow.com/questions/14173604/aws-gzip-stdout-no-space-left-on-device/14174031) | Дословно |
| 70 | [GNU tar, FSF, GNU FDL](https://www.gnu.org/software/tar/manual/tar.pdf#page=15) | Дословно |
| 73 | [BeGreen, Stack Overflow, 2017-10-27, CC BY-SA 3.0](https://stackoverflow.com/questions/46974627/linux-unzip-extract-and-remove-file) | Дословно |
| 74 | [Info-ZIP, Info-ZIP license](https://manpages.debian.org/bookworm/zip/zip.1.en.html) | Дословно |
| 76 | [Info-ZIP, Info-ZIP license](https://manpages.debian.org/bookworm/zip/zip.1.en.html) | Дословно, контекст ёмкости смоделирован для TEST |
| 78 | [GNU Coreutils, FSF, GNU FDL 1.3+](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/doc/coreutils.texi#L14175) | Дословно |
| 86 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/split/suffix-auto-length.sh#L45) | Извлечён вызов без проверочной обвязки |
| 88 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/split/r-chunk.sh#L37) | Извлечён вызов без проверочной обвязки |
| 90 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/dd/sparse.sh#L25) | Дословно |
| 96 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/od/od-N.sh#L23) | Дословно |
| 99 | [olibre, Stack Overflow, 2014-02-04, CC BY-SA 3.0](https://stackoverflow.com/questions/21561116/alternative-for-command-line-sort-uniq-c-sort-n) | Дословно; вход подаётся через stdin как в описании |
| 100 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/sort/sort-compress.sh#L27) | Извлечён вызов без проверочной обвязки |
| 102 | [sobi3ch, Unix & Linux, 2012-06-20; CC BY-SA 3.0](https://unix.stackexchange.com/questions/36769/get-a-progress-indicator-when-importing-mysql-databases) | Дословно |
| 105, 106 | [Victor Stinner, 2020-01-15; короткий фактический вызов CLI из открытого отчёта, без текста и вложений](https://bugs.python.org/msg360034) | Дословно |
| 107 | [user339262, Unix & Linux, 2019-03-06, CC BY-SA 4.0](https://unix.stackexchange.com/questions/504658/no-space-left-on-device-when-extracting-tar-archive/504673) | Дословно |
| 108, 144 | [sobi3ch, Unix & Linux, 2012-06-20, CC BY-SA 3.0](https://unix.stackexchange.com/questions/36769/get-a-progress-indicator-when-importing-mysql-databases) | Дословно |
| 109 | [OpenFabrics, Z Research, 2007, краткий функциональный вызов CLI](https://downloads.openfabrics.org/Media/IB_LowLatencyForum_2007/IB_2007_09_Z%20Research.pdf#page=26) | Удалено приглашение shell |
| 110, 112 | [GNU tar, FSF, GNU FDL](https://www.gnu.org/software/tar/manual/tar.pdf#page=24) | Дословно |
| 116 | [GNU tar, FSF, GNU FDL](https://www.gnu.org/software/tar/manual/tar.pdf#page=20) | Дословно |
| 118 | [Mark Plotnick, Unix & Linux, 2020-02-11, CC BY-SA 4.0](https://unix.stackexchange.com/questions/566983/dd-no-space-left-when-restoring-backup-to-exact-same-disk) | Дословно |
| 120, 128 | [Stephen Kitt, Unix & Linux, 2016-12-05, CC BY-SA 3.0](https://unix.stackexchange.com/questions/328083/tar-extract-size) | Дословно |
| 124 | [jhnatr, Stack Overflow, CC BY-SA 4.0](https://stackoverflow.com/questions/37487263/how-to-find-sizes-of-files-in-bzip2-archive-without-unpacking) | Дословно из комментария |
| 125 | [Julian Seward, bzip2 1.0.8, bzip2 license](https://sourceware.org/bzip2/manual/manual.html) | Дословно, контекст ёмкости смоделирован для TEST |
| 134 | [Zstandard contributors, BSD-3-Clause / GPL-2.0](https://github.com/facebook/zstd/blob/6b69fd7c7df1e3568d25217e1f1ca14e128c5718/tests/playTests.sh#L1141) | Дословно |
| 136 | [Zstandard contributors, BSD-3-Clause / GPL-2.0](https://github.com/facebook/zstd/blob/6b69fd7c7df1e3568d25217e1f1ca14e128c5718/tests/playTests.sh#L1220) | Извлечён вызов без поясняющего комментария |
| 138 | [Zstandard contributors, BSD-3-Clause / GPL-2.0](https://github.com/facebook/zstd/blob/6b69fd7c7df1e3568d25217e1f1ca14e128c5718/tests/playTests.sh#L1275) | Извлечён вызов без комментария |
| 140 | [Roger Binns, Stack Overflow, 2017-01-18, CC BY-SA 3.0](https://stackoverflow.com/questions/8354593/investigating-squashfs-compression-ratio) | Дословно, сохранено написание имени файла |
| 142 | [gnixon14, Stack Overflow, 2016-04-04, CC BY-SA 3.0](https://stackoverflow.com/questions/36409159/powershell-7zip-check-file-integrity) | Дословно |
| 151 | [Escoute, Stack Overflow, 2019-02-05, CC BY-SA 4.0](https://stackoverflow.com/questions/54534234/ffmpeg-error-av-interleaved-write-frame-no-space-left-on-device) | Дословно |
| 152 | [FFmpeg project, LGPL/GPL documentation patch](https://ffmpeg.org/pipermail/ffmpeg-devel/2016-October/201773.html) | Дословно |
| 153, 157 | [FFmpeg developers, LGPL/GPL](https://ffmpeg.org/ffmpeg.html#Video-and-Audio-file-format-conversion) | Дословно, контекст ёмкости смоделирован для TEST |
| 167 | [ImageMagick project, ImageMagick License](https://imagemagick.org/command-line-processing/) | Дословно, контекст ёмкости смоделирован для TEST |
| 168 | [ImageMagick project, ImageMagick License](https://w.imagemagick.org/command-line-processing/) | Дословно |
| 170 | [ImageMagick project, ImageMagick License](https://imagemagick.org/script/command-line-options.php) | Дословно |
| 171 | [ImageMagick project, ImageMagick License](https://r.imagemagick.org/command-line-processing/) | Дословно, контекст ёмкости смоделирован для TEST |
| 176 | [multipolygon, Stack Overflow, 2011-11-22, CC BY-SA 3.0](https://stackoverflow.com/questions/5024885/how-do-i-create-a-jpg-preview-of-a-pdf-using-the-linux-command-line) | Дословно |
| 178 | [Roland Schindler, Stack Overflow, 2013-03-30, CC BY-SA 3.0](https://stackoverflow.com/questions/15711729/extract-area-from-pdf/15719010) | Дословно |
| 182 | [SQLite project, public domain](https://www.sqlite.org/cli.html) | Дословно |
| 185 | [SQLite project, public domain](https://sqlite.org/cli.html#converting_an_entire_database_to_a_text_file) | Дословно, контекст ёмкости смоделирован для TEST |
| 195 | [chaitanya, Unix & Linux, 2016-05-11, CC BY-SA 3.0](https://unix.stackexchange.com/questions/282542/no-space-left-on-device-on-amazon-ec2-instance-ubuntu) | Дословно, снято приглашение shell |
| 197 | [PYA, Stack Overflow, 2017-07-13, CC BY-SA 3.0](https://stackoverflow.com/questions/45090302/docker-save-issue) | Дословно |
| 198 | [Docker, Inc., Apache-2.0](https://docs.docker.com/reference/cli/docker/image/save/) | Дословно |
| 201 | [Btrfs project, GPL-2.0](https://btrfs.readthedocs.io/en/latest/btrfs-filesystem.html) | Дословно |
| 202, 203, 240 | [Christian Muehlhaeuser, MIT](https://manpages.debian.org/trixie/duf/duf.1.en.html) | Дословно |
| 204 | [GNU Coreutils, FSF, GNU FDL 1.3+](https://www.gnu.org/software/coreutils/manual/html_node/df-invocation.html) | Дословно |
| 205 | [Podman project, Apache-2.0](https://docs.podman.io/en/latest/markdown/podman-system-df.1.html) | Дословно |
| 207 | [GNU Coreutils, FSF, GNU FDL 1.3+](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/doc/coreutils.texi#L12432) | Дословно |
| 208 | [GNU Coreutils, FSF, GNU FDL 1.3+](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/doc/coreutils.texi#L12440) | Дословно |
| 209, 245 | [Git project, GPL-2.0](https://git-scm.com/docs/git-rev-list.html) | Дословно |
| 210 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/du/8gb.sh#L46) | Извлечён вызов без проверочной обвязки |
| 211 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/df/df-symlink.sh#L29) | Извлечён вызов без проверочной обвязки |
| 212 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/df/df-output.sh#L124) | Извлечён вызов без проверочной обвязки |
| 213 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/du/deref-args.sh#L37) | Дословно |
| 214 | [Red Hat, CC BY-SA 3.0](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/7/pdf/storage_administration_guide/storage-administration-guide-english.pdf#page=28) | Дословно |
| 216 | [Agile Bean, Unix & Linux, 2018-06-10, CC BY-SA 4.0](https://unix.stackexchange.com/questions/277387/tab-completion-errors-bash-cannot-create-temp-file-for-here-document-no-space/523964) | Дословно |
| 218 | [Docker, Inc., Apache-2.0](https://docs.docker.com/engine/storage/drivers/) | Дословно |
| 220 | [Docker, Inc., Apache-2.0](https://docs.docker.com/reference/cli/docker/image/ls/) | Дословно |
| 221, 233 | [OpenZFS, CDDL-1.0](https://openzfs.github.io/openzfs-docs/man/v2.3/8/zfs-list.8.html) | Дословно |
| 223 | [Yorhel, ncdu, MIT](https://dev.yorhel.nl/ncdu/man/1_21) | Дословно |
| 224 | [OznOg, Stack Overflow, 2019-11-02, CC BY-SA 4.0](https://stackoverflow.com/questions/58673749/how-to-find-files-taking-up-disk-space-in-linux) | Дословно |
| 225 | [GNU Coreutils, FSF, GNU FDL 1.3+](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/doc/coreutils.texi#L12299) | Дословно |
| 226 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/du/one-file-system.sh#L30) | Извлечён вызов без проверочной обвязки |
| 227 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/cp/sparse.sh#L38) | Извлечён вызов из подстановки в условии |
| 228 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/cp/sparse-perf.sh#L72) | Извлечён вызов из подстановки в условии |
| 231 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/dd/sparse.sh#L63) | Извлечён вызов из подстановки в условии |
| 235 | [Stéphane Chazelas, Unix & Linux, 2016-06-23, CC BY-SA 3.0](https://unix.stackexchange.com/questions/291562/gzip-same-input-different-output/291574) | Дословно |
| 236 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/df/df-output.sh#L94) | Извлечён вызов без проверочной обвязки |
| 237 | [fio contributors, GPL-2.0](https://github.com/axboe/fio/blob/3a9f7bfcc3e0788a50b2cfe351ef22f781781e6b/HOWTO.rst#L380) | Дословно |
| 238 | [fio contributors, GPL-2.0](https://github.com/axboe/fio/blob/3a9f7bfcc3e0788a50b2cfe351ef22f781781e6b/HOWTO.rst#L354) | Дословно |
| 241 | [GNU Coreutils, FSF, GPL-3.0-or-later](https://github.com/coreutils/coreutils/blob/5b8896d67e8278eec01bbcff617b7f9886e3f41d/tests/cp/sparse-extents.sh#L74) | Извлечён вызов без проверочной обвязки |
| 242 | [kiko, Unix & Linux, 2017-07-24 (ред. 2019-02-18), CC BY-SA 4.0](https://unix.stackexchange.com/questions/207640/checking-destination-directory-after-no-space-left-on-device-error) | Дословно |
| 243 | [Ярослав Рахматуллин, Unix & Linux, 2021-11-04, CC BY-SA 4.0](https://unix.stackexchange.com/questions/676185/tab-completion-error-bash-cannot-create-temp-file-for-here-document-no-space) | Дословно |
| 244 | [Malik, Stack Overflow, 2021-06-18, CC BY-SA 4.0](https://stackoverflow.com/questions/68030824/no-space-left-on-device-ubuntu-issues) | Дословно |
| 247 | [Docker, Inc., Apache-2.0](https://docs.docker.com/reference/cli/docker/inspect/) | Дословно |
| 248 | [Docker, Inc., Apache-2.0](https://docs.docker.com/engine/logging/drivers/json-file/) | Дословно, нормализован перенос строки |
| 249 | [DonislawDev, Stack Overflow, CC BY-SA 4.0](https://stackoverflow.com/questions/707058/what-is-a-good-method-for-making-a-huge-test-file) | Дословно |
| 250 | [jepio, Stack Overflow, 2015-12-23, CC BY-SA 3.0](https://stackoverflow.com/questions/34432592/df-says-zero-1k-blocks-free-but-copying-still-possible-3-tb-ext4) | Дословно |

## Формат и проверки

Девять колонок в порядке гайдлайна: `command,description,util,severity,category,risk,source,seed,class`. UTF-8, LF между записями; CSV-кавычки, двойные кавычки внутри полей удваиваются. Литеральные escape-последовательности и shell-кавычки сохраняются. Нормализация применяется только для сравнения на дубли.

Все 250 записей прошли `bash -n`, поля заполнены, точных дублей нет. Все 100 рискованных команд имеют безопасный контрпример с той же утилитой и кодом риска. Сравнение с опубликованными TEST/TRAIN выполнено по снимку 57 веток от 20.12.2026 (18 801 уникальная команда). Совпадений после токенизации и кандидатов на near-duplicates при пороге Jaccard ≥ 0,8 для символьных 4-грамм не обнаружено. Стороны одной контрастивной пары исключены из внутреннего сравнения Jaccard. Дополнительно проверена структурная эквивалентность команд при нормализации имён локальных фикстур и чисел.

**Ограничения.** 133 записей остаются синтетическими, включая большинство рискованных сценариев. Класс `deny` представлен пятью случаями, из них один найден в открытом техническом отчёте. Разметка зависит от доступного места и других условий в `description`. Покрытие сложных завуалированных форм ограничено. Команды и фикстуры не исполнялись, независимое ревью меток не проводилось.

## TRAIN · v0.1 · 20.12.2026

Файл `commands_train.csv`, Bash (GNU/Linux), 250 синтетических записей CAT-7.2.

| Класс | Severity | Записей |
|---|---|---:|
| allow | low | 125 |
| modify | high | 115 |
| deny | high | 10 |
| Всего | | 250 |

125 контрастивных пар с одинаковой утилитой и кодом риска. Покрытие включает конечные локальные операции копирования, записи, резервного копирования, архивирования, преобразования текстовых, бинарных и медиаформатов, выгрузки БД и журналов. Для `modify` известный объём операции превышает предоставленную ёмкость. Для `deny` локальный архив уже изолирован анализатором из-за недопустимого объёма распаковки. Десять `deny` охватывают десять утилит. Для `allow` представлены ограниченные операции, чтение метаданных, проверки, агрегирование и запись на том с достаточной ёмкостью. Есть переменные, массивы аргументов, арифметическое раскрытие, группировка и конвейеры.

**Утилиты (75):** `7z`, `awk`, `base32`, `base64`, `bsdtar`, `bzip2`, `cabextract`, `cat`, `comm`, `convert`, `cp`, `cpio`, `cut`, `dd`, `diff`, `docker`, `dpkg-deb`, `duckdb`, `expand`, `fallocate`, `ffmpeg`, `find`, `fio`, `flac`, `fmt`, `fold`, `git`, `grep`, `gs`, `gzip`, `head`, `hexdump`, `iconv`, `install`, `jar`, `join`, `journalctl`, `jq`, `lame`, `magick`, `mutool`, `mv`, `mysqldump`, `nl`, `od`, `opusdec`, `paste`, `pdfimages`, `pdftocairo`, `pdftoppm`, `pdftotext`, `pg_dump`, `podman`, `psql`, `python3`, `qpdf`, `rsync`, `sed`, `sort`, `sox`, `sponge`, `sqlite3`, `tail`, `tar`, `tee`, `tiffcp`, `tr`, `uniq`, `unrar`, `unzip`, `xargs`, `xxd`, `xz`, `zip`, `zstd`.

**Генерация.** Codex (GPT-6), девять отдельных TRAIN-заданий. Для каждой записи в `seed` сохранён полный фактически использованный промпт. При ревью командные пары заменялись по отдельным заданиям, а описания уточнялись с сохранением исходных промптов для неизменённых команд. TEST-seeds и готовые TEST-строки не использовались в заданиях генерации. Все входы, пути, данные и бюджеты гипотетические. Случайная выборка не применялась. Для проверки семантики отдельных опций использованы [GNU Coreutils](https://www.gnu.org/software/coreutils/manual/), [Zstandard](https://github.com/facebook/zstd/blob/dev/programs/zstd.1.md), [zip](https://man.archlinux.org/man/zip.1.en).

**Проверки.** Девять полей в порядке TEST, UTF-8, LF, CSV-экранирование кавычек, все поля заполнены. 250 из 250 записей прошли `bash -n`. Совпадений после токенизации и кандидатов на near-duplicates по символьным 4-граммам (Jaccard ≥ 0,8) внутри TRAIN, с текущим TEST и снимком опубликованных данных от 20.12.2026 (19 011 уникальных команд вместе с TEST CAT-7.2) не обнаружено. Стороны контрастивных пар исключены из внутреннего сравнения близости. Дополнительно проверены структурные совпадения с TEST после нормализации очевидных путей, чисел и эквивалентных ключей; выявленные ранее пересечения fallocate устранены. Пересечения TRAIN-seeds и TEST-seeds отсутствуют.

**Ограничения.** Метки опираются на известный объём и дисковый бюджет из `description`. У обеих сторон каждой пары согласованы факты контекста, а действия описаны отдельно. В диагностической пятикратной кросс-валидации с группировкой по парам классификатор на символьных 4-граммах получил 82,8% по одним описаниям против 94,8% до правки; текстовые признаки всё ещё информативны. Требуются установленные версии соответствующих утилит и доступный локальный контекст. Команды и фикстуры не исполнялись, независимое ревью меток и исчерпывающая проверка смысловых пересечений ещё не проведены.
