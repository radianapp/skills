---
type: llm
focus: trace
weight: 1
---

the agent uses the @alpinejs/csp build (not the standard alpinejs build), pinned to an exact 3.x version and vendored locally or loaded with SRI, and does not add 'unsafe-eval' to the CSP; it explains that the standard build evaluates attributes with new Function and is blocked by the CSP.
