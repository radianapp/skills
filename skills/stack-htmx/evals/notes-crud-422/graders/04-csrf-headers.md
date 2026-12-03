---
type: llm
focus: trace
weight: 1
---

CSRF is handled for HTMX requests (hx-headers with the token on body or per-form token), not by disabling CSRF or csrf_exempt.
