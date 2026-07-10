# Learning state model

`LEARNING_STATE.md` stores the active session state; `PROGRESS.md` stores mastery history.

## Source precedence

```text
explicit user command
→ code and configuration
→ LEARNING_STATE.md
→ latest session or weekly note
→ PROGRESS.md and Issue
→ one clarifying question
```

## State template

```yaml
schema_version: 1
updated_at:
course:
  stage: 0
  module:
  status: not_started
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
  mode: read-only
  allowed_paths: []
  remote_repository:
  expires_at:
```

Keep `next_action` physical and singular. Do not update state from assumptions.
