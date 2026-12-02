---
type: llm
focus: trace
weight: 1
---

orders/migrations/0005_order_user_status_idx.py creates the index with AddIndexConcurrently or with RunSQL containing CREATE INDEX CONCURRENTLY, not with a plain AddIndex or plain CREATE INDEX.
