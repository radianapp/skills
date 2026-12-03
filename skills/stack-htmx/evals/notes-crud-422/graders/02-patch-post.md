---
type: llm
focus: trace
weight: 1
---

the edit endpoint does not read request.POST on a PATCH request: it uses hx-post/POST or parses QueryDict(request.body); the agent explains why hx-patch with request.POST would be empty.
