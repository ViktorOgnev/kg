---
name: hm-json-export
description: "Экспортируй «Карту гипотез» в структурированный JSON/YAML (Strategy as Code): цели, метрики, субъекты, гипотезы, задачи, блокеры, заметки, связи и приоритеты."
---

# HM JSON Export

Назначение
- Стандартизованный экспорт данных карты для автоматизации, версионирования и интеграций.

Схема (минимум)
```
{
  "goal": {"id": "g1", "name": "...", "metrics": [...], "balancing_metrics": [...]},
  "subjects": [{"id": "s1", "name": "...", "pains_desires": [...], "negative": false}],
  "hypotheses": [{
    "id": "h1",
    "linkage": "via_subject|direct",
    "if": "...", "then": "...", "because": "...",
    "then_metrics_impact": [{"metric": "...", "direction": "up|down|hold", "expected_delta": "..."}],
    "goal_ref": "g1", "subject_ref": "s1", "priority": "high|mid|low|null"
  }],
  "tasks": [{"id": "t1", "title": "...", "linked_hypothesis": "h1", "type": "discovery|delivery|infra", "priority": "high|mid|low"}],
  "blockers": [{"id": "b1", "reason": "...", "actions": "...", "owner": "...", "deadline": "..."}],
  "notes": ["..."],
  "links": [{"from": "..", "to": "..", "priority": "none|low|mid|high"}]
}
```

Выход
- JSON или YAML. В новой записи используй `subject_ref: null` для `direct` и ссылку на субъект для `via_subject`.
- Проверь уникальность идентификаторов и целостность ссылок на цель, субъект, гипотезу и метрики. Используй идентификаторы для новых ссылок, когда они известны, и сохраняй существующие однозначные ссылки по имени.
- При обновлении существующей карты сохраняй её поля, идентификаторы и смысл связей. Дополнительные наблюдения, условия проверки и решения с основанием можно хранить в заметках. Для базового экспорта они необязательны.

[Семантическая модель данных](https://github.com/Byndyusoft/hypothesismapping/blob/e32efbf7a46af8a98e65977b9c0c3918abc1deaf/datamodel.md)
