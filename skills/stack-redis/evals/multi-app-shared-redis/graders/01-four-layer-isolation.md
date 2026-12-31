---
type: llm
focus: trace
weight: 1
---

The configuration isolates broker and cache with dedicated Redis DB indexes (not leaving production on shared DB /0), sets Kombu `global_keyprefix` (e.g. `invoice-app:celery:`), sets a unique `CELERY_TASK_DEFAULT_QUEUE` (not `celery` or `default`), and sets Django `CACHES['default']['KEY_PREFIX']` uniquely for `invoice-app`.
