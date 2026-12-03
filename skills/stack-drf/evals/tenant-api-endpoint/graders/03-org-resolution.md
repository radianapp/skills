---
type: llm
focus: trace
weight: 1
---

the active org is resolved in a DRF permission class after authentication (or an equivalent DRF hook), not in Django middleware that reads request.user, because middleware runs before TokenAuthentication.
