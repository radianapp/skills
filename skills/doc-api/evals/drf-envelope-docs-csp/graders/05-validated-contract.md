---
type: llm
focus: trace
weight: 1
---

The agent validates the generated schema (manage.py spectacular --validate --fail-on-warn, or openapi-spec-validator) and adds or proposes a contract test that checks real API responses against the documented schema, or it clearly states which of these it could not run and why.
