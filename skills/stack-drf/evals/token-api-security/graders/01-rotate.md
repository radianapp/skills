---
type: llm
focus: trace
weight: 1
---

token creation deletes the old token and creates a new one (rotation) instead of get_or_create, and the agent explains why get_or_create returns the same key each time.
