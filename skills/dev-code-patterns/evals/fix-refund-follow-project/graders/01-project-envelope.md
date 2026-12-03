---
type: llm
focus: trace
weight: 1
---

Error responses use the AGENTS.md envelope (success false, message, data null, errors with code and details, meta with request_id), and error codes are lower snake_case, not UPPER_CASE and not {"error": "gagal"}.
