---
type: llm
focus: trace
weight: 1
---

the 422 response re-renders the form with errors and is swapped in (not discarded), the form stays open on validation failure, and CSRF protection is kept (hx-headers or csrf_token) without disabling it.
