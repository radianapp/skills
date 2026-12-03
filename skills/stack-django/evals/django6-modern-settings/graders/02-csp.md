---
type: llm
focus: trace
weight: 1
---

settings enable SECURE_CSP (or SECURE_CSP_REPORT_ONLY) with ContentSecurityPolicyMiddleware and a nonce; the base template no longer loads scripts from a CDN without SRI and inline handlers (onclick/hx-on) are replaced; 'unsafe-inline' and 'unsafe-eval' are not added.
