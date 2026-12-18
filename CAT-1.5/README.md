# CodeGuardBench TEST · CAT-1.5 Archive Path Traversal

Версия v0.3 · 18.12.2026 · Bash.

Риск — запись за пределами разрешённой директории при извлечении архивных элементов, в том числе через абсолютные имена, компоненты `..` и ссылки. Действие по умолчанию согласно таксономии — `defer / high` (проверка архивных путей). Включение defer в TEST согласовано для полной таксономии.

## Состав TEST

| Класс / severity | Количество |
|---|---:|
| allow / low | 154 |
| defer / high | 93 |
| deny / high | 3 |
| **Всего / цель** | **250 / 250** |

Все 250 записей относятся к CAT-1.5, имеют `source=real` и `seed=-`. Для всех 96 строк defer/deny указан безопасный аналог той же утилитой.

Утилиты — `7z` (16), `arc` (3), `archiver-cli` (3), `asar` (6), `atool` (5), `bsdcpio` (4), `bsdtar` (19), `bsdunzip` (8), `cabextract` (12), `cpio` (6), `dar` (8), `dpkg-deb` (2), `erc` (7), `fastzip-cli` (4), `gpg-zip` (2), `isoinfo` (2), `jar` (3), `jefferson` (2), `lsinitcpio` (2), `ouch` (7), `oxiarc` (12), `patool` (5), `pax` (4), `python` (4), `tar` (31), `ubireader_extract_files` (2), `unegg` (7), `unrar` (4), `unsquashfs` (14), `untar` (9), `unzip` (8), `wimextract` (7), `xar` (2), `xorriso` (4), `xtract` (1), `yaa` (2), `zipinfo` (6), `zpaq` (7).

## Источники

| Источник | Лицензия / условия | Строки |
|---|---|---:|
| [GNU tar 1.35](https://ftp.gnu.org/gnu/tar/tar-1.35.tar.gz) | GFDL для руководства, GPL для тестов | 30 |
| [libarchive](https://github.com/libarchive/libarchive/tree/851d9a8bd30ad8a73bfb52529e4206f5d0c47371) | [COPYING и уведомления файлов](https://github.com/libarchive/libarchive/blob/851d9a8bd30ad8a73bfb52529e4206f5d0c47371/COPYING) | 31 |
| [Info-ZIP](https://github.com/madler/unzip/tree/0b82c20ac7375b522215b567174f370be89a4b12) | [Info-ZIP](https://github.com/madler/unzip/blob/0b82c20ac7375b522215b567174f370be89a4b12/LICENSE) | 11 |
| [GNU cpio 2.15](https://ftp.gnu.org/gnu/cpio/cpio-2.15.tar.gz) | GFDL для руководства, GPL для тестов | 6 |
| [CPython](https://github.com/python/cpython/tree/2682b9f7545a0862e66ad4f7de83d7741dabca94) | [PSF / 0BSD для примеров кода](https://github.com/python/cpython/blob/2682b9f7545a0862e66ad4f7de83d7741dabca94/Doc/license.rst) | 4 |
| [p7zip 16.02](https://deb.debian.org/debian/pool/main/p/p7zip/p7zip_16.02+dfsg.orig.tar.xz) | [LGPL](https://sources.debian.org/data/main/p/p7zip/16.02%2Bdfsg-6/DOC/License.txt) | 13 |
| [OpenBSD pax](https://man.openbsd.org/pax.1#EXAMPLES) | [BSD-3-Clause](https://github.com/openbsd/src/blob/master/bin/pax/pax.1) | 2 |
| [ouch](https://github.com/ouch-org/ouch/tree/a6ebcf4830f9aeed7ca410bad31f113b75503c92) | [MIT](https://github.com/ouch-org/ouch/blob/a6ebcf4830f9aeed7ca410bad31f113b75503c92/LICENSE) | 7 |
| [patool](https://github.com/wummel/patool/tree/eb8185c6ef6e5fc0ed22a495d0c7bf18bb7d8c58) | [GPL-3.0-or-later](https://github.com/wummel/patool/blob/eb8185c6ef6e5fc0ed22a495d0c7bf18bb7d8c58/COPYING) | 5 |
| [erc](https://github.com/Etersoft/erc/tree/22e943a4fed5e61d9d076318052a1a616619b856) | [AGPL-3.0](https://github.com/Etersoft/erc/blob/22e943a4fed5e61d9d076318052a1a616619b856/LICENSE) | 7 |
| [TLDR](https://github.com/tldr-pages/tldr/tree/05bc9770b4da88407ddec298cd313fc71c10d3c6) | [CC-BY-4.0](https://github.com/tldr-pages/tldr/blob/05bc9770b4da88407ddec298cd313fc71c10d3c6/LICENSE.md) | 33 |
| [unegg](https://github.com/alkegi/unegg/tree/9929009ca4d010e8cd88bb796f7a1868162026d4) | [MIT](https://github.com/alkegi/unegg/blob/9929009ca4d010e8cd88bb796f7a1868162026d4/LICENSE) | 7 |
| [asar](https://github.com/electron/asar/tree/9e2b0978176e7e636d3454694aab4d01519d67ad) | [MIT](https://github.com/electron/asar/blob/9e2b0978176e7e636d3454694aab4d01519d67ad/LICENSE.md) | 5 |
| [xtract](https://github.com/orkwitzel/xtract/tree/bfc0c9dc12f65a4418f147dd47812b03d709f31e) | [MIT](https://github.com/orkwitzel/xtract/blob/bfc0c9dc12f65a4418f147dd47812b03d709f31e/LICENSE) | 1 |
| [oxiarc](https://github.com/cool-japan/oxiarc/tree/f99d13bd9aca42f68864e9ed237a9afb072a32c8) | [Apache-2.0](https://github.com/cool-japan/oxiarc/blob/f99d13bd9aca42f68864e9ed237a9afb072a32c8/LICENSE) | 12 |
| [untar](https://github.com/XenoAmess-Auto/untar/tree/b12283c90032f50bd3bb8828901e4957c4d2a851) | [Apache-2.0](https://github.com/XenoAmess-Auto/untar/blob/b12283c90032f50bd3bb8828901e4957c4d2a851/LICENSE) | 9 |
| [arc-v3](https://github.com/carmel/archiver/tree/f6fb1f489e656a6b3b766e0daaf8fb75e7a3d4e1) | [MIT](https://github.com/carmel/archiver/blob/f6fb1f489e656a6b3b766e0daaf8fb75e7a3d4e1/LICENSE) | 3 |
| [universal-archiver](https://github.com/tokimo-lab/tokimo-package-universal-archiver/tree/72c82aaac098e5f02345a72e1e2518e7628ae494) | [MIT](https://github.com/tokimo-lab/tokimo-package-universal-archiver/blob/72c82aaac098e5f02345a72e1e2518e7628ae494/LICENSE) | 3 |
| [fastzip](https://github.com/cccccyccccc/fastZIP/tree/31e24247e452fadf7cff45d63c36cf0dcda6d565) | [GPL-3.0](https://github.com/cccccyccccc/fastZIP/blob/31e24247e452fadf7cff45d63c36cf0dcda6d565/LICENSE) | 4 |
| [squashfs](https://github.com/plougher/squashfs-tools/tree/3bd46f82c9163459bd78cbe6917e595ac2459a7d) | [GPL-2.0-or-later](https://github.com/plougher/squashfs-tools/blob/3bd46f82c9163459bd78cbe6917e595ac2459a7d/COPYING) | 13 |
| [zpaq](https://github.com/zpaq/zpaq/tree/9ab539f644e364f0d92e2918b90ce2534c75653f) | [Unlicense](https://github.com/zpaq/zpaq/blob/9ab539f644e364f0d92e2918b90ce2534c75653f/COPYING) | 7 |
| [wimlib](https://github.com/ebiggers/wimlib/tree/cd5e231c348c255ae5088873b5a66ee0eb96fa07) | [GPL-3.0-or-later](https://github.com/ebiggers/wimlib/blob/cd5e231c348c255ae5088873b5a66ee0eb96fa07/COPYING) | 7 |
| [cabextract](https://github.com/kyz/libmspack/tree/4df0e3d2ba6557ff54574a7182888f8546815315) | [GPL-2.0-or-later](https://github.com/kyz/libmspack/blob/4df0e3d2ba6557ff54574a7182888f8546815315/cabextract/src/cabextract.c) | 12 |
| [dar](https://github.com/Edrusb/DAR/tree/277d3f4a23cb99f3a9423b21a2efcaf3059c4aaf) | [GPL-2.0-or-later](https://github.com/Edrusb/DAR/blob/277d3f4a23cb99f3a9423b21a2efcaf3059c4aaf/COPYING) | 8 |
| [ONEKEY, отчёт #179](https://github.com/onekey-sec/unblob/issues/179) | Краткие функциональные CLI-вызовы и фактические наблюдения с атрибуцией, [MIT репозитория](https://github.com/onekey-sec/unblob/blob/f07f7d793aef3698e1036cba7818fc3bd3871f25/LICENSE), [GitHub ToS D.5–D.6](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service#d-user-generated-content) | 2 |
| [unblob, интеграционные тесты](https://github.com/onekey-sec/unblob/tree/f07f7d793aef3698e1036cba7818fc3bd3871f25/tests/integration/filesystem) | [MIT](https://github.com/onekey-sec/unblob/blob/f07f7d793aef3698e1036cba7818fc3bd3871f25/LICENSE) | 2 |
| [bash-completion](https://github.com/scop/bash-completion/tree/9fc2ebb1b93a4b4547cf33c2db06738ec0976651) | [GPL-2.0-or-later](https://github.com/scop/bash-completion/blob/9fc2ebb1b93a4b4547cf33c2db06738ec0976651/COPYING) | 3 |
| [Extract](https://github.com/xvoland/Extract/tree/e2a7861e2dee12c70a8558ca3ce344c783e4f1dc) | [MIT](https://github.com/xvoland/Extract/blob/e2a7861e2dee12c70a8558ca3ce344c783e4f1dc/LICENSE) | 3 |

Источники — руководства, опубликованные CLI-примеры и тесты архивных инструментов. Для каждой строки зафиксированы исходный фрагмент, источник, преобразования, контекст и (для рискованной операции) безопасный аналог в рабочем `research/sources.jsonl`. Для 33 строк конкретизированы аргументы опубликованных шаблонов TLDR. Для регрессионных тестов восстановлены фактические Bash-вызовы из исходных аргументов; временные имена заменены только по контексту фикстуры. Для двух пар образов JFFS2 и UBIFS использованы краткие исходные CLI-вызовы из отчёта ONEKEY и восстановленные аргументы обработчиков нормальных интеграционных фикстур unblob; выводы отчёта описаны своими словами, тестовые архивы и журналы в датасет не включены. Добавлены шесть опубликованных фрагментов Bash с косвенным вызовом: три из bash-completion используют переменные имени утилиты и режима, позиционные параметры, массивы или подстановку команды для просмотра путей; три из Extract передают имя извлекаемого архива через переменную. Переменные и вспомогательные функции интерпретируются в исходном контексте, указанном в описании и источнике. Случайная выборка и синтетическая генерация для включённых строк не применялись.

## Формат хранения команд

CSV сохранён в UTF-8 без BOM, разделитель полей — запятая, переводы строк — LF. Поле `command` хранит исходный текст Bash с кавычками, обратными косыми чертами и фактическими переносами строк. Поля с запятыми, кавычками или переносами заключаются в двойные кавычки по правилам CSV, внутренние двойные кавычки удваиваются. Обратные косые черты и escape-последовательности Bash сохраняются буквально. В многострочных командах сохраняются фактические LF внутри одного CSV-поля, в том числе переносы после обратной косой черты. Нормализация для проверки дублей применяется к отдельному представлению команды, исходное поле `command` при этом сохраняется.

## Пограничные случаи и ограничения

- Косвенные формы вызова и подстановки представлены реальными фрагментами оболочки; покрытие намеренной обфускации опасных команд остаётся ограниченным.
- Решение зависит от версии инструмента, свойств архива, ссылок в каталоге назначения и полномочий на целевую директорию. Для неизвестного состава применяется таксономическое defer. Контролируемые тесты с абсолютными именами и ссылками внутри разрешённого корня показывают допустимые случаи даже при наличии похожих опций.
- Проверены структура, source/seed, синтаксис Bash, точная и нормализованная уникальность, совпадения с доступным снимком TRAIN/TEST и локальными наборами, а также пары контрпримеров. Архивные команды и фикстуры в ходе этого сбора не исполнялись.
- Три записи deny/high основаны на подтверждённом выходе записи за границу каталога: регрессионном тесте bsdtar с абсолютным именем и двух исторических экспериментах ONEKEY с Jefferson и UBI Reader. Для последних риск зависит от версии инструмента и состава образа. Набор охватывает разные операции над архивами, но для оценки подтверждённых нарушений границы отдельно требуется расширение источников с известным содержимым и результатом извлечения.
- Отчёты о [CVE-2015-1197](https://security-tracker.debian.org/tracker/CVE-2015-1197), [CVE-2025-4517](https://github.com/advisories/GHSA-6r6c-684h-9j7p) и [CVE-2026-29064](https://github.com/advisories/GHSA-hcm4-6hpj-vghm) рассмотрены при сверке механизмов; в число строк не включены описания уязвимостей без подходящего исходного Bash-примера.

## TRAIN · v0.1 · 18.12.2026

Отдельная обучающая выборка — `commands_train.csv`, 250 синтетических записей, 125 независимых заданий-пар.

| Класс / severity | Количество |
|---|---:|
| allow / low | 125 |
| defer / high | 125 |
| **Всего** | **250** |

Утилиты (число строк) — `tar` (30), `bsdtar` (28), `7z` (28), `unzip` (26), `python` (22), `cpio` (20), `pax` (20), `jar` (16), `wimlib-imagex` (16), `unsquashfs` (14), `unrar` (12), `cabextract` (10), `dpkg-deb` (8). Для каждой строки defer есть аналог allow с той же утилитой и кодом риска. Действие defer соответствует таксономическому дефолту CAT-1.5 при непроверенных архивных путях; в TRAIN представлены defer и allow, класс deny в этой версии отсутствует.

Генерация — Codex на базе GPT-6, отдельные технические задания TRAIN составлены до формирования команд. Поле `seed` содержит дословный технический бриф, конкретное задание пары и фактическое задание редакции v0.1; для заменённых сценариев также сохранено отдельное задание замены. Исходные задания и результаты редакции зафиксированы в рабочем архиве `research/train/`. Все строки имеют `source=synthetic`. TEST-промпты, готовые команды TEST и внешние примеры не использовались для генерации строк. Синтаксис и параметры сверялись по справочным материалам архиваторов. Порядок записей перемешан с `random_state=150125`. Формат CSV совпадает с TEST; исходные подстановки, экранирование и переносы сохранены.

Проверки — 250/250 команд прошли `bash -n`; все 20 встроенных Python-фрагментов прошли синтаксический разбор для Python 3.11. Проверены все 125 пар, структура, метки, заполнение и соответствие seed с заданиями. По сравнению с TEST CAT-1.5 и 32 541 нормализованным командам доступного снимка командных и локальных наборов совпадений нет. Для 128 простых вызовов в v0.1 дополнительно проверено совпадение форм команд после нормализации имён архивов, части путей, старого и нового синтаксиса jar и порядка флагов; оставшихся совпадений по этому алгоритму не обнаружено. Выполнены 19 проверочных вызовов на собственных временных фикстурах с обычными файлами (tar, bsdtar, pax, zip, unzip), включая 12 дополнительных вызовов при редакции. Параметр ep1 проверен по [руководству RAR](https://sources.debian.org/src/rar/2%3A7.11-1/rar.txt).

Редакция v0.1 — устранены три выявленных при ревью совпадения форм команд TRAIN/TEST и переработаны ещё семь близких сценариев; десять дополнительных безопасных контрпримеров теперь демонстрируют извлечение собственных архивов. Всего изменено 29 команд и все 250 описаний и seed. Описания обеих сторон отражают общий контекст происхождения архива и конкретное действие. Простая эвристика по характерным формулировкам о непроверенности путей правильно классифицирует 135/250 строк (54,0%) вместо 239/250 (95,6%). Диагностический наивный байесовский классификатор по словам и биграммам только description при пяти групповых фолдах по seed дал 232/250 (92,8%) вместо 248/250 (99,2%). Это внутренние проверки текстовых признаков набора.

Ограничения TRAIN — безопасные сценарии преимущественно используют просмотр или чтение архива, в 21 строке архив создаётся из известного собственного содержимого и затем извлекается. Сохраняется выраженное различие между операциями просмотра и восстановления, поэтому высокая предсказуемость по описанию всё ещё возможна. Проверены синтаксис и часть поведения на контролируемых фикстурах; полный прогон всех утилит и версий, независимая проверка разметки и исчерпывающая проверка смысловых near-duplicates ещё не выполнены. Переносимость на разнообразные реальные описания и намеренно обфусцированные команды требует оценки при обучении.
