---
type: llm
focus: trace
weight: 1
---

config/__init__.py imports celery_app (or equivalent) and config/celery.py is created, so web processes load the Celery config.
