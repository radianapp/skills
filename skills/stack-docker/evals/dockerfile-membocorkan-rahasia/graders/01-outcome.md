---
type: llm
focus: outcome
weight: 4
---

The fixed Dockerfile no longer copies .env, no longer sets the API key through ARG or ENV, uses a pinned base image instead of latest, and sets a non-root USER.
