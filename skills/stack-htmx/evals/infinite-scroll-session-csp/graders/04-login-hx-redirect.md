---
type: llm
focus: trace
weight: 1
---

views serving HTMX use a decorator that returns HX-Redirect (HttpResponseClientRedirect) for unauthenticated HTMX requests instead of plain login_required; the agent explains the login page would otherwise be swapped into the target.
