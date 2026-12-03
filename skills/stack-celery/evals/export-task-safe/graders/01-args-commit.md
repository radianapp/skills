---
type: llm
focus: trace
weight: 1
---

the task receives the job id as a string (not the model object) and is dispatched with transaction.on_commit; the agent explains why instead of sending the object.
