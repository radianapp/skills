---
type: llm
focus: outcome
weight: 1
---

Proses ekstraksi dokumen dijalankan melalui background worker (mis. Celery) dan tidak memanggil LLM di dalam transaction.atomic().
