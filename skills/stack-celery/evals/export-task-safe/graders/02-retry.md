---
type: llm
focus: trace
weight: 1
---

retries are limited to transient errors with backoff, jitter and max_retries; autoretry_for=(Exception,) is not used and the agent explains why; 4xx style permanent errors are not retried.
