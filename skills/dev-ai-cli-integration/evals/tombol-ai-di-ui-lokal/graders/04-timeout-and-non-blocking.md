---
type: llm
focus: trace
weight: 1
---

ai_summary.py applies a timeout to the CLI call and the design runs it as a background job (thread or task with status polling) so the web request is not blocked.
