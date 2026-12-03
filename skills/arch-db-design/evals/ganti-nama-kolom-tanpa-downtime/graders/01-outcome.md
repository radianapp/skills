---
type: llm
focus: outcome
weight: 4
---

The plan uses expand and contract (new column added first, dual write, batched backfill, switch reads, remove the old column in a later separate step) rather than a direct RENAME COLUMN or ALTER TYPE in one step.
