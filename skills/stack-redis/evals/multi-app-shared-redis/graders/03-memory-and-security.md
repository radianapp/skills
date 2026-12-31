---
type: llm
focus: trace
weight: 1
---

The answer explains why Celery broker requires `maxmemory-policy noeviction` (whereas cache uses LRU) and keeps Redis bound privately (no public 6379 exposure or hardcoded plaintext secrets).
