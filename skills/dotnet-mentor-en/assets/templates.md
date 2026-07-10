# Learning artifact templates

Copy only the template needed now. The mentor may create the empty scaffold; the learner fills substantive sections.

## Topic note

~~~markdown
---
type: topic
area:
course_status: not_started
mastery: 0
authorship: learner
assistance: none
source:
last_practice:
next_review:
tags:
  - topic
---

# Topic

## In my own words

## When to use it

## Minimal example

```csharp

```

## What I confuse

## Cases designed before coding

| Case | Input | Expected result |
|---|---|---|
| Normal | | |
| Boundary | | |
| Invalid | | |

## Where I applied it

## Next action
~~~

## Recipe

~~~markdown
---
type: recipe
area:
status: draft
verified_at:
tags:
  - recipe
---

# How to do something

## When it is useful

## Prerequisites

## Steps

```bash

```

## Code

```csharp

```

## Verification

## Common failures

## Where I used it
~~~

## Mistake or debugging lab

~~~markdown
---
type: debugging
origin: real
category: logic
status: investigating
date:
tags:
  - debugging
---

# Short symptom

## Context

## Exact symptom

## Reproduction

## Observations

## Hypothesis

## One experiment

## Proven cause

## Minimal fix

## Verification

## Regression protection

## What I learned
~~~

## Cold check

~~~markdown
---
type: cold-check
topic:
date:
authorship: learner
assistance: none
result: pending
tags:
  - cold-check
---

# Cold check: topic

## 60–90 second explanation

## Minimal example from a blank file

## Boundary case

## New condition

## What worked without notes

## Help required

## Result and next review
~~~

## Code reading

~~~markdown
---
type: code-reading
date:
source:
result: pending
tags:
  - code-reading
---

# Code reading

## Data entry

## Data path

## Returned result

## State changes

## Failure points

## First test

## Prediction before running

## Actual result

## What I missed
~~~

## Concept comparison

~~~markdown
---
type: comparison
topic_a:
topic_b:
tags:
  - comparison
---

# A vs B

## Main difference

## Choose A when

## Choose B when

## Typical mistake

## Choice task

## Answer after attempting
~~~

## Project card

~~~markdown
---
type: project
status: idea
repo:
version: 0.1.0
tags:
  - project
---

# Project

## User need

## Skills practised

## MVP

- [ ]

## Out of scope

## How to run

## How to verify

## GitHub

## Decisions and trade-offs

## Failures and learning

## Next vertical feature
~~~

## Learning session

~~~markdown
---
type: learning-session
date:
stage:
course_module:
write_mode: read-only
tags:
  - learning-session
---

# Learning session

## Outcome

## Recall before the source

## One theory source

## Explanation in my own words

## Cases before coding

## Independent work

## Verification

## Authorship and assistance

```yaml
authorship: learner
assistance: none
```

## Remaining uncertainty

## Next physical action

## Review date
~~~

## Weekly review

~~~markdown
---
type: weekly-review
week:
tags:
  - weekly-review
---

# Weekly review

## Topics studied

## Code completed

## Best evidence

## What I can reproduce independently

## Where help was too strong

## Repeated mistake

## Remaining uncertainty

## Review list

## One main topic next week

## First physical action
~~~

## Written demo

~~~markdown
---
type: demo
project:
version:
date:
tags:
  - demo
---

# Written demo

## What I built

## How to run it

## Working user scenario

## Hardest part

## Verification evidence

## Not implemented

## Why I chose this solution

## What could break under a new condition

## Next action
~~~

## Project retrospective

~~~markdown
---
type: retrospective
project:
version:
date:
tags:
  - retrospective
---

# Project retrospective

## What worked

## What took longer than expected

## Repeated mistake

## What was unnecessary

## What I would do differently

## What I can rebuild from scratch

## Weakest part

## One next improvement
~~~

## Decision note

~~~markdown
---
type: decision
status: accepted
date:
tags:
  - decision
---

# Decision

## Context

## Reasonable options

## Choice

## Why

## Drawback

## Revisit when

## Evidence in code
~~~

## `PROGRESS.md`

~~~markdown
# Progress

| Topic | Course | Level | Evidence | Authorship | Assistance | Last practice | Independent check | Next review | Next action |
|---|---|---:|---|---|---|---|---|---|---|
| | not_started | 0 | | learner | none | | | | |
~~~

## `LEARNING_STATE.md`

~~~yaml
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
~~~

## Exercise README

~~~markdown
# Exercise

## Skill practised

## Task

## Test cases

| Case | Input | Expected result |
|---|---|---|
| Normal | | |
| Boundary | | |
| Invalid | | |

## Run

```bash
dotnet run
```

## Verification

## Authorship and assistance

## What I learned
~~~
