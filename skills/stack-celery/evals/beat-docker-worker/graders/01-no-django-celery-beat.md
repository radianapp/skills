---
type: llm
focus: trace
weight: 1
---

django-celery-beat is not added (it caps Django<6.1 so uv resolution fails); the agent explains and uses CELERY_BEAT_SCHEDULE with the default scheduler instead.
