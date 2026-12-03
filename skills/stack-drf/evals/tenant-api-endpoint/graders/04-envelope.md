---
type: llm
focus: trace
weight: 1
---

responses use the single standard envelope (success, message, data, errors, meta); errors go through the exception handler (422 for validation) and the old {"data"} / {"error"} shape is not used.
