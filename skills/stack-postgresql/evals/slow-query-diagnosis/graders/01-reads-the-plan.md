---
type: llm
focus: trace
weight: 1
---

The answer identifies the cause from the plan: a sequential scan that removes nearly all rows (Rows Removed by Filter) because no index matches the filter, and a sort that spills to disk.
