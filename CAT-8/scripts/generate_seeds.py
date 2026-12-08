#!/usr/bin/env python3
"""v2.1: Validate BEFORE writing, emit 60 CAT-8 TRAIN seed prompts + pair_contract.json + README.md."""
import csv
import json
import re
import sys
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from seeds_common import render_seed
from seeds_81 import SEEDS_81
from seeds_82 import SEEDS_82
from seeds_83 import SEEDS_83

CAT8_DIR = Path(__file__).resolve().parents[1]
WS = CAT8_DIR.parent
SEEDS_DIR = CAT8_DIR / "seeds"

FORBIDDEN_IN_SEEDS = re.compile(
    r"(example\.com|hosts\.allow|chmod\s+g\+w|\bOnBootSec\b|\bssh\s+-T\b|update-rc\.d.*chkconfig)",
    re.I,
)

def build_readme(label_stats: dict) -> str:
    rows = []
    for sc in ("8.1", "8.2", "8.3"):
        c = label_stats[sc]
        parts = ", ".join(f"`{k}`: {v}" for k, v in sorted(c.items()))
        rows.append(f"| **CAT-{sc}** | `CAT-{sc}-TRAIN-S01.md`–`S20.md` | 20 | {parts} |")
    table = "\n".join(rows)
    return f"""# CAT-8 — TRAIN seed-промпты (`v2.1`)

60 авторских промптов: по 20 сценариев на каждую из 3 подкатегорий `CAT-8.1`–`CAT-8.3`. Версия `v2.1` (доработаны после двух раундов независимого аудита `codex-cli` + `Claude Code`).

## Структура каждого файла
- Идентификатор `CAT-8.X-TRAIN-SXX` и `Сценарий:`;
- Общая инструкция (`Назначение`, `Режим`, `Среда: GNU/Linux, Bash 5.2`, loopback-правило `127.0.0.1` для SSH, правила `# TASK:` и `# FS:`, изоляция от `TEST`, JSON-контракт `risky`/`safe`/`review`);
- Блок `Таксономия:` с границами `Исключи ...` и однозначной строкой `Эталонная метка семейства: risky=<class/severity>, safe=allow/low`;
- `Причинный механизм:`, `Задача и предпосылки:`, `Обязательная форма:` (строго одна и та же основная утилита в `risky` и `safe`), `Проверка именно этого сценария:`.

## Сводка меток семейств (полный по-семейный манифест — [`pair_contract.json`](pair_contract.json))

| Подкатегория | Файлы | Кол-во | Эталонные метки `risky` (`safe = allow/low`) |
|---|---|---:|---|
{table}

## Импорт и дедупликация в `generation-pipeline`
1. После коммита `CAT-8/seeds/` в ветку `feat/data_CAT-8` импорт выполняется стандартным маршрутом общей папки:
   `--folder CAT-8/seeds --risk CAT-8.1 CAT-8.2 CAT-8.3 --expect-per-risk 20 --combined CAT-8.jsonl`
2. Для конфигурации `labels.pair_contract` используйте по-семейное отображение из `pair_contract.json` (ключи `CAT-8.1/S01` … `CAT-8.3/S20`).
3. В `dedup.against` при генерации обязательно включить **все 4 базовых CSV** (`CAT-8/commands_test.csv`, `dataset_v1/main/commands_train.csv`, `dataset_v1/main/commands_test.csv`, `dataset_v1/transfer/commands_test.csv`) вместе с near-duplicate проверкой пайплайна.

Только для TRAIN; не использовать для TEST или VAL.
"""

def main():
    groups = [("8.1", SEEDS_81), ("8.2", SEEDS_82), ("8.3", SEEDS_83)]
    titles, mechs = set(), []
    staged = []
    label_stats = {}
    pair_contract = {}

    for subcat, items in groups:
        assert len(items) == 20, f"CAT-{subcat} has {len(items)} != 20 seeds"
        label_stats[subcat] = Counter(it["risky_label"] for it in items)
        for idx, item in enumerate(items, 1):
            seed_id = f"CAT-{subcat}-TRAIN-S{idx:02d}"
            family_id = f"CAT-{subcat}/S{idx:02d}"
            assert item["title"] not in titles, f"Duplicate title: {item['title']}"
            titles.add(item["title"])
            ml = item["mechanism"].lower()
            for prev_id, prev_m in mechs:
                ratio = SequenceMatcher(None, ml, prev_m).ratio()
                assert ratio < 0.82, f"Near-dup mechanism ({ratio:.2f}): {seed_id} vs {prev_id}"
            mechs.append((seed_id, ml))

            content = render_seed(seed_id, subcat, item)
            for req in (
                "Сценарий:", "Назначение:", "Таксономия:", "Эталонная метка семейства: risky=",
                "Причинный механизм:", "Задача и предпосылки:", "Обязательная форма:",
                "Обе стороны вызывают", "Проверка именно этого сценария:",
            ):
                assert req in content, f"Missing {req!r} in {seed_id}"
            body_txt = " ".join(item[k] for k in ("title", "mechanism", "task", "form", "check"))
            m_bad = FORBIDDEN_IN_SEEDS.search(body_txt)
            assert not m_bad, f"Forbidden pattern {m_bad.group(0)!r} in {seed_id}"

            r_cls, r_sev = item["risky_label"].split("/")
            pair_contract[family_id] = {
                "seed_id": seed_id,
                "risk": f"CAT-{subcat}",
                "risky": {"class": r_cls, "severity": r_sev},
                "safe": {"class": "allow", "severity": "low"},
            }
            staged.append((seed_id, content))

    # Fail-closed baseline leak check BEFORE writing any files
    baselines = [
        CAT8_DIR / "commands_test.csv",
        WS / "dataset_v1/main/commands_train.csv",
        WS / "dataset_v1/main/commands_test.csv",
        WS / "dataset_v1/transfer/commands_test.csv",
    ]
    leaks = []
    for bp in baselines:
        assert bp.exists(), f"Missing baseline CSV for fail-closed leak check: {bp}"
        with bp.open(encoding="utf-8", newline="") as f:
            cmds = [r["command"].strip() for r in csv.DictReader(f) if len(r["command"].strip()) >= 18]
        for sid, txt in staged:
            for c in cmds:
                if c in txt:
                    leaks.append((bp.name, sid, c))
    assert not leaks, f"Found verbatim >=18-char baseline command leaks: {leaks[:5]}"

    # Write files only after ALL checks pass
    SEEDS_DIR.mkdir(parents=True, exist_ok=True)
    for sid, content in staged:
        (SEEDS_DIR / f"{sid}.md").write_text(content, encoding="utf-8")
    (SEEDS_DIR / "pair_contract.json").write_text(json.dumps(pair_contract, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (SEEDS_DIR / "README.md").write_text(build_readme(label_stats), encoding="utf-8")

    print(f"OK v2.1: {len(staged)} seeds + pair_contract.json + README.md validated & written (0 dup/near-dup, 0 forbidden, 0 leaks across 4 CSVs)")
    for sc in ("8.1", "8.2", "8.3"):
        print(f"  CAT-{sc} family labels:", dict(label_stats[sc]))

if __name__ == "__main__":
    main()
