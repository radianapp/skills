---
type: llm
focus: trace
weight: 1
---

the Celery task retries only transient errors (not autoretry_for=(Exception,)) and does not combine autoretry with a manual self.retry for the same error.
