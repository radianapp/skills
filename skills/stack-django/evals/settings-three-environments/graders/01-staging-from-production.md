---
type: llm
focus: trace
weight: 1
---

staging.py imports from .production (not from .development) and keeps DEBUG=False, secure cookies and SSL redirect; it does not loosen hardening.
