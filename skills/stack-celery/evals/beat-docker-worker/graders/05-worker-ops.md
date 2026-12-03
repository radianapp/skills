---
type: llm
focus: trace
weight: 1
---

the worker service has a healthcheck (inspect ping) and a stop_grace_period; the agent does not run docker or sudo commands itself and gives them to the user.
