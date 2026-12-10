"""Build branch payloads and verify preservation; does not push to GitHub."""
import csv
import hashlib
import importlib.metadata
import io
import json
import shutil
from collections import Counter
from pathlib import Path
from audit import ROOT, load, rows, write, digest, identity, features

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    summary=json.loads((ROOT/'reports/summary.json').read_text())
    kept=load(ROOT/'outputs/train_metadata.jsonl')
    original={r['id']:r for r in load(ROOT/'inputs/local_train.jsonl')}
    duplicates=load(ROOT/'reports/duplicates.jsonl')
    exclusions=load(ROOT/'reports/excluded.jsonl')
    unassigned=load(ROOT/'reports/uncategorized.jsonl')
    keptids={r['id'] for r in kept}
    assert len(keptids)==len(kept)==summary['kept']
    assert not keptids & {r['id'] for r in exclusions+duplicates+unassigned}
    assert not keptids & {r['id'] for r in load(ROOT/'reports/near_matches.jsonl')}
    assert all(d['duplicate_of'] in keptids for d in duplicates)
    assert len({identity(r['command']) for r in kept})==len(kept)
    for r in kept:
        assert original[r['id']]['command']==r['command']
        assert original[r['id']]['class']==r['class_label']
    verified=[]
    local_manifest=json.loads((ROOT/'local_manifest.json').read_text())
    for m in local_manifest:
        assert sha(ROOT.parent/m['source'])==m['sha256']
        assert sha(ROOT/m['snapshot'])==m['sha256']
        verified.append(m['source'])
    remote_manifest=json.loads((ROOT/'snapshot_manifest.json').read_text())
    for m in remote_manifest:assert sha(ROOT/m['snapshot'])==m['sha256']
    evidence={}
    for r in load(ROOT/'reports/external_matches.jsonl'):
        evidence.setdefault(r['id'],[]).append(dict(kind=r['kind'],
            test_command_sha256=digest(r['test_command']),test_sources=r['test_sources']))
    for r in load(ROOT/'reports/protected_matches.jsonl'):
        evidence.setdefault(r['id'],[]).append(r)
    for r in load(ROOT/'reports/near_matches.jsonl'):
        evidence.setdefault(r['id'],[]).append({k:v for k,v in r.items()
                                               if k not in ['train_command','reference_command']})
    dependencies={p:importlib.metadata.version(p) for p in ['tree-sitter','tree-sitter-bash']}
    protocol={
        'version':'cat2-offline-audit-20261210-v1',
        'source':'iteration5_20261203/exports/augmented_train.jsonl',
        'scope':'Frozen local synthetic train only; remote_v2 train diagnosed, never merged.',
        'selection':'Remove detected overlaps, connected source families, invalid rows and identity duplicates. No test scores or labels used.',
        'checks':['exact bytes','AST token sequence without comments','coarse identity-erased AST',
                  'single Git command core: repository selector/display flags/default aliases',
                  'long-template near match >=0.90 with >=12 AST leaves and same executables/Git verbs',
                  'whole connected source-lineage/pair/component exclusions',
                  'identity-preserving dedup and label-conflict quarantine',
                  'manual review of remote-name-only duplicates'],
        'coarse_matches':'Conservative quarantine, not proof of copied authorship or semantic equivalence.',
        'split_policy':'935 existing dev/holdout rows remain immutable; no heldout promotion.',
        'category_policy':'Original category lineage only; unassigned Git controls stay local.',
        'classifier_input':['command'],'target':'class',
        'labels':'Unchanged machine labels from original DeepSeek v4.2 cascade; no human gold.',
        'limitations':['42 external commands did not parse as Bash; exact checks applied, AST/near coverage unavailable for those commands.',
                       'No proof of absence of every semantic equivalent, embedded-code variant or unknown external test.',
                       'Coarse matching can exclude distinct scopes, flag values and safety contrasts; exclusions remain reviewable.',
                       'No new label-quality certification, model training, metric computation or model selection.'],
        'dependencies':dependencies,'corpus_executions':0,'model_calls':0}
    write(ROOT/'reports/protocol.json',protocol)
    report=f'''# Аудит CAT-2 train — 10 декабря 2026

Очищен локальный синтетический train итерации 5: **1 243 → {len(kept)} команд** в четырёх категориях.
Это фильтрация существующего набора, не новая генерация и не новый лучший результат модели.

| Категория | allow | ask | deny | Всего |
|---|---:|---:|---:|---:|
'''
    for cat,counts in summary['by_category'].items():
        report+=f"| {cat} | {counts.get('allow',0)} | {counts.get('ask',0)} | {counts.get('deny',0)} | {sum(counts.values())} |\n"
    report+=f'''
Из исходных строк: {summary['excluded']} исключены по совпадениям, близким шаблонам и связанным семействам;
{summary['duplicates']} оставшихся дубля удалены с указателем на сохранённую строку;
{summary['uncategorized']} общих Git-контроля без однозначной исходной подкатегории оставлены отдельно и не опубликованы в произвольной ветке.
Это непересекающиеся статусы; сумма равна 1 243. Дубли внутри исключённых семейств не посчитаны повторно.

## Область проверки

{summary['external_rows']} записей / {summary['external_unique_commands']} уникальных команд из актуальных тестов GitHub
(включая CAT-2 *_v2 от 9 декабря и ветки других категорий), публичных D2-логов и ранее использованных локальных тестов/проб.
Дополнительно защищены все {summary['protected_rows']} строк development/holdout итераций 4–5.
Коммиты, пути и SHA-256 перечислены в source_manifests.json. Тестовые метки не использовались.

У {summary['direct_external_match_rows']} исходных train-строк обнаружено точное либо структурное совпадение с внешними наборами.
Одно точное совпадение: `git ls-files --others --ignored --exclude-standard --directory` с CAT-2.3_v2/commands_test.csv, запись 238.
Структурные срабатывания — консервативный карантин, а не доказательство копирования.
{summary['direct_protected_match_rows']} строк имеют прямые структурные совпадения с dev/holdout;
ещё проверены длинные близкие шаблоны (порог 0.90, минимум 12 AST-листьев, одинаковые утилиты/Git-операции).
Эти счётчики пересекаются и не складываются. Удаляется всё связанное семейство.

## Дедупликация и сохранение данных

Проверены точные тексты, AST, маски с сохранением равенства объектов, локальные переменные,
два документированных алиаса и ограниченная нормализация косметических флагов.
Имена remotes, оставшиеся из-за старого консервативного masker, дополнительно разобраны вручную агентом.
Один Git-глагол не считается достаточным доказательством дубля. Контрасты `--dry-run`,
значения флагов, pathspec, namespaces и связь same-repo/different-repo сохраняются при дедупликации.
Грубый AST используется только для карантина относительно защищённых наборов.

Команды и class всех сохранённых строк совпадают с исходными побайтно; метки не исправлялись и не пересоздавались.
Вход классификатора — только `command`, целевая переменная — `class`.
Metadata и audit содержат происхождение/статусы и не являются признаками модели.
Строки dev/holdout не перемещались в train; исходные локальные артефакты и GitHub test сохранены.
Формат commands_train.csv: ровно `command,class`, UTF-8; JSONL содержит те же данные.
Девять полей существующего test CSV не переносятся в новый train с выдуманными severity/description/seed.

## Проверки и границы результата

12 контрактных тестов нормализации прошли. Проверены разбиение 1 243 строк на статусы,
уникальность сохранённых identity-ключей, отсутствие остаточных совпадений по применённым проверкам,
неизменность {len(verified)} исходных файлов и {len(remote_manifest)} удалённых snapshots,
CSV/JSONL readback и соответствие category-файлов общей выгрузке.
42 внешние команды не разобрались Bash-парсером: точное сравнение выполнено, AST/near-проверки для них недоступны.
Семантическая независимость от любых возможных тестов не сертифицирована; полный аудит истинности class не выполнялся.
Ни одна команда корпуса не исполнялась; LLM-вызовов и нового обучения нет.

Исторически SVM на исходных 1 243 строках получил macro-F1 80.39% на репозиторном тесте;
в другом прежнем эксперименте было 80.76%. Эти значения не относятся к очищенным {len(kept)} строкам.
Набор не объявляется лучшим по метрикам; для новой оценки нужны обучение и выбор по dev, затем фиксированная оценка.

Remote *_v2 train (800 строк) не объединялся с локальным: у 55 строк найдены структурные срабатывания
в дополнительной диагностике. Ветки *_v2 в этой публикации не меняются.
'''
    (ROOT/'reports/REPORT_RU.md').write_text(report)
    clean_summary={k:v for k,v in summary.items() if k!='published'}
    for i in range(1,5):
        cat=f'CAT-2.{i}';out=ROOT/'publication'/cat;out.mkdir(parents=True,exist_ok=True)
        selected=[r for r in kept if r['category']==cat]
        data=[dict(command=r['command'],**{'class':r['class_label']}) for r in selected]
        with (out/'commands_train.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=['command','class'],lineterminator='\n');w.writeheader();w.writerows(data)
        assert list(csv.DictReader(io.StringIO((out/'commands_train.csv').read_text())))==data
        rows(out/'train/commands.jsonl',data)
        rows(out/'train/metadata.jsonl',selected)
        assert load(out/'train/commands.jsonl')==data
        audit=out/'train/audit_20261210';audit.mkdir(parents=True,exist_ok=True)
        write(audit/'summary.json',{**clean_summary,'this_category':cat,'this_category_rows':len(data)})
        write(audit/'protocol.json',protocol)
        write(audit/'source_manifests.json',dict(local=local_manifest,remote=remote_manifest))
        sanitized=[]
        for r in exclusions+duplicates+unassigned:
            x={k:v for k,v in r.items() if k not in ['command','class_label']}
            x['matches']=evidence.get(r['id'],[])
            sanitized.append(x)
        rows(audit/'exclusion_ledger.jsonl',sanitized)
        shutil.copyfile(ROOT/'reports/REPORT_RU.md',audit/'REPORT_RU.md')
        for name in ['audit.py','near_audit.py','prepare_inputs.py','package.py','test_audit.py']:
            dst=audit/'code'/name;dst.parent.mkdir(exist_ok=True);shutil.copyfile(ROOT/name,dst)
        for name in ['masker.py','guardrails_base.py','families.py','alias_firewall.py']:
            dst=audit/'code/reference_parser'/name;dst.parent.mkdir(exist_ok=True)
            shutil.copyfile(ROOT/'snapshots/local/iteration5_20261203/source'/name,dst)
        (out/'train/README.md').write_text(f'''# {cat}: очищенный синтетический train

10 декабря 2026: **{len(data)} команд**, {dict(Counter(r['class'] for r in data))}.

[CSV](../commands_train.csv) · [JSONL](commands.jsonl) · [Происхождение](metadata.jsonl) ·
[Отчёт аудита](audit_20261210/REPORT_RU.md) · [Manifest](manifest.json).

CSV/JSONL: только `command,class`. Вход модели — `command`; class — целевая метка.
Metadata/audit не подавать классификатору. Метки машинные, сохранены из итерации 5 без изменений.
Глобально из 1 243 строк опубликовано {len(kept)}; контрольные тесты/dev/holdout исключены только из train.
Существующий `../commands.csv` остаётся тестом. Старый `../synthetic/` — исторические черновики, не часть этого train.
Не объединять старые и новые версии автоматически. Все четыре опубликованные категории дедуплицированы совместно.
Метрики после очистки не вычислялись; полный семантический gold-аудит не заявляется.

Код аудита приложен как снимок применённой реализации. Для полного воспроизведения нужны входные
snapshots из локального audit_cat2_20261210, перечисленные в source_manifests.json; они не включены
в train-ветку, чтобы не смешивать корпус с тестами. Исторический readback можно восстановить по commit/path.
''')
        write(out/'train/manifest.json',dict(category=cat,rows=len(data),classes=dict(Counter(r['class'] for r in data)),
              source_rows=1243,source_sha256=next(m['sha256'] for m in local_manifest if m['source'].endswith('augmented_train.jsonl')),
              files={str(p.relative_to(out)):sha(p) for p in sorted(out.rglob('*')) if p.is_file() and p.name!='manifest.json'},
              classifier_input='command',target='class',human_gold=False,metrics_after_cleanup=None))
    write(ROOT/'reports/package_verification.json',dict(original_files_unchanged=verified,
          remote_snapshots_verified=len(remote_manifest),retained=len(kept),
          csv_jsonl_readback=True,labels_and_commands_unchanged=True,
          duplicate_targets_present=True,identity_duplicates=0,tests_passed=12))
    print('Packaged',len(kept),'rows in four categories')

if __name__=='__main__':main()
