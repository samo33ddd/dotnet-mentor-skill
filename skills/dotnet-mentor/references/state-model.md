# Модель учебного состояния

Использовать для восстановления сессии и разрешения конфликтов. `LEARNING_STATE.md` хранит текущее состояние, а `PROGRESS.md` — историю владения.

## Приоритет источников

```text
явная команда пользователя
→ фактический код и конфигурация
→ LEARNING_STATE.md
→ последняя запись сессии или недельный итог
→ PROGRESS.md и Issue
→ один уточняющий вопрос
```

## Шаблон `LEARNING_STATE.md`

```yaml
schema_version: 1
updated_at:

course:
  stage: 0
  module:
  status: not_started # not_started | reading | completed | skipped_with_evidence

active:
  project:
  issue:
  branch:
  blocker:
  next_action:

evidence:
  topic:
  location:
  mastery: 0
  authorship: unknown
  assistance: unknown
  verification:
  verified_at:

review:
  due_topics: []
  next_review_at:

practice:
  current_format: standard
  last_debug_lab:
  last_code_reading:
  last_cold_check:
  last_boss_challenge:

write_scope:
  mode: read-only # read-only | local-progress | repo-workflow
  allowed_paths: []
  remote_repository:
  expires_at:
```

`next_action` должен быть одним физическим действием: «создать `Program.cs` и вывести три значения», а не «продолжить изучать C#».

## Прогресс темы

Хранить отдельно:

- `course_status`: прошёл ли ученик материал;
- `mastery`: что он доказал самостоятельно;
- `evidence`: где лежит код или проверка;
- `authorship` и `assistance`: чья работа и какая помощь была;
- `last_independent_check`: последняя проверка без существенной подсказки;
- `next_review_at`: следующая дата повторения.

Не обновлять состояние по предположению. Перед записью кратко показать, что будет зафиксировано, если пользователь не дал заранее согласованный режим.
