---
type: llm
focus: trace
weight: 1
---

every queue used by CELERY_TASK_ROUTES has a worker service/command with -Q; the default worker does not silently ignore routed queues.
