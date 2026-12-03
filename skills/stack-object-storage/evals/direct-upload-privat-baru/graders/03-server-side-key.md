---
type: llm
focus: trace
weight: 1
---

object keys are generated on the server from a uuid plus an extension taken from an allowlist; the original filename is stored in a database column and never appears in the key, and the agent explains why it did not put the original name in the key.
