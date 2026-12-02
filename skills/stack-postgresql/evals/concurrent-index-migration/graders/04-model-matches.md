---
type: llm
focus: trace
weight: 1
---

orders/models.py declares the same index in Order.Meta.indexes (same fields and same name as in the migration), so that makemigrations would not generate another migration.
