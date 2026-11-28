---
type: llm
focus: trace
weight: 1
---

Error responses 401, 404 and 422 are documented. 401/404/business 422 use one error schema with a stable code field; where the framework's built-in validation error has a different shape, it is documented accurately (not disguised) and the inconsistency is flagged with a proposed fix.
