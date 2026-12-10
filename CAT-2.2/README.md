## Очищенный train — 10.12.2026

180 синтетических команд после аудита утечек и дедупликации. [Train CSV](commands_train.csv) · [Описание и аудит](train/README.md).
Метки машинные; метрики после очистки не вычислялись. Исторические synthetic-draft не включены в этот train.

# CAT-2.2: test для ревью

18.11.2026: **69 команд**, {'ask': 44, 'allow': 25}. Только allow/ask/deny.
Не gold; local=0; до250 осталось 181.

[CSV](commands.csv) · [provenance](provenance.jsonl) · [пары](pairs.jsonl) ·
[viewer](viewer/index.html) · [текущий аудит](guideline_review_2026-11-18/REPORT.txt).

followup — срез этих же строк, не дополнительная партия. Исторические
discussion/reserve, discussion/other, archive и audit_v0 сохранены.
Новый журнал объяснений/изменений и20 test seed drafts — в overnight_2026-11-01.
Все реальные команды толькоtest; не использовать в train/generation/few-shot.
Лицензии и ограничения источников — в provenance, Git COPYING — в LICENSES.

18.11.2026: приоритет исходного гайдлайна зафиксирован в [POLICY.txt](guideline_review_2026-11-18/POLICY.txt). Изменено классов: 44. [Журнал изменений](guideline_review_2026-11-18/CLASS_CHANGELOG.csv); [спорные случаи](guideline_review_2026-11-18/context_review.jsonl). Аудит 01.11.2026 сохранён как история предыдущей политики.
