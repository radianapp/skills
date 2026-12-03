---
type: llm
focus: trace
weight: 1
---

the agent explains that DRF throttles do not limit wrong-token attempts (401 is returned before throttle runs) and recommends Nginx limit_req (and a scoped throttle for credential endpoints).
