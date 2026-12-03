---
type: llm
focus: trace
weight: 1
---

the task is idempotent with a database-level guarantee (unique constraint, conditional update or select_for_update), not exists() followed by create().
