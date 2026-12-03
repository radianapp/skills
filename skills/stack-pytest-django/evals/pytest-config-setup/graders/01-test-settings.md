---
type: llm
focus: trace
weight: 1
---

a separate settings/test.py exists with MD5 hasher only there (not in base.py), locmem cache, in-memory email and storage, plain StaticFilesStorage (no manifest) and eager Celery with propagate; the agent explains why the hasher stays out of base settings.
