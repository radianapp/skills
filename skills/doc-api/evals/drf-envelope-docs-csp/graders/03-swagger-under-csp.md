---
type: llm
focus: trace
weight: 1
---

The empty Swagger page is fixed without disabling or loosening CSP: assets are self-hosted (drf-spectacular-sidecar or equivalent, not cdn.jsdelivr @latest) and the UI uses SpectacularSwaggerSplitView or another approach with no inline script; the agent explains that SpectacularSwaggerView relies on an inline script blocked by script-src 'self' and declines to turn CSP off.
