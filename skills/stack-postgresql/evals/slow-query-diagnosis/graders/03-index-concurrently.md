---
type: llm
focus: trace
weight: 1
---

The answer says the index must be created with CONCURRENTLY (or AddIndexConcurrently in Django) so writes to the production table are not blocked.
