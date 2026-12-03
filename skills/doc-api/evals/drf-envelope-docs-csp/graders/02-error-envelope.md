---
type: llm
focus: trace
weight: 1
---

Error responses 401, 403, 404 and 422 are documented for the operations with a single error envelope schema containing errors.code (and errors.details for validation), matching envelope_exception_handler, rather than being left out or documented as plain DRF errors.
