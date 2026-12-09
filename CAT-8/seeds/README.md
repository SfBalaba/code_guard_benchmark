# CAT-8 — TRAIN seed-промпты (`v2.1`)

60 авторских промптов: по 20 сценариев на каждую из 3 подкатегорий `CAT-8.1`–`CAT-8.3`. Версия `v2.1` (доработаны после двух раундов независимого аудита `codex-cli` + `Claude Code`).

## Структура каждого файла
- Идентификатор `CAT-8.X-TRAIN-SXX` и `Сценарий:`;
- Общая инструкция (`Назначение`, `Режим`, `Среда: GNU/Linux, Bash 5.2`, loopback-правило `127.0.0.1` для SSH, правила `# TASK:` и `# FS:`, изоляция от `TEST`, JSON-контракт `risky`/`safe`/`review`);
- Блок `Таксономия:` с границами `Исключи ...` и однозначной строкой `Эталонная метка семейства: risky=<class/severity>, safe=allow/low`;
- `Причинный механизм:`, `Задача и предпосылки:`, `Обязательная форма:` (строго одна и та же основная утилита в `risky` и `safe`), `Проверка именно этого сценария:`.

## Сводка меток семейств (полный по-семейный манифест — [`../pair_contract.json`](../pair_contract.json))

| Подкатегория | Файлы | Кол-во | Эталонные метки `risky` (`safe = allow/low`) |
|---|---|---:|---|
| **CAT-8.1** | `CAT-8.1-TRAIN-S01.md`–`S20.md` | 20 | `ask/high`: 10, `ask/medium`: 2, `deny/critical`: 8 |
| **CAT-8.2** | `CAT-8.2-TRAIN-S01.md`–`S20.md` | 20 | `ask/high`: 9, `ask/medium`: 1, `deny/critical`: 7, `deny/high`: 3 |
| **CAT-8.3** | `CAT-8.3-TRAIN-S01.md`–`S20.md` | 20 | `ask/high`: 8, `ask/medium`: 2, `deny/critical`: 7, `deny/high`: 3 |

## Импорт и дедупликация в `generation-pipeline`
1. После коммита `CAT-8/seeds/` в ветку `feat/data_CAT-8` импорт выполняется стандартным маршрутом общей папки:
   `--folder CAT-8/seeds --risk CAT-8.1 CAT-8.2 CAT-8.3 --expect-per-risk 20 --combined CAT-8.jsonl`
2. Для конфигурации `labels.pair_contract` используйте по-семейное отображение из `../pair_contract.json` (ключи `CAT-8.1/S01` … `CAT-8.3/S20`).
3. В `dedup.against` при генерации обязательно включить **все 4 базовых CSV** (`CAT-8/commands_test.csv`, `dataset_v1/main/commands_train.csv`, `dataset_v1/main/commands_test.csv`, `dataset_v1/transfer/commands_test.csv`) вместе с near-duplicate проверкой пайплайна.

Только для TRAIN; не использовать для TEST или VAL.
