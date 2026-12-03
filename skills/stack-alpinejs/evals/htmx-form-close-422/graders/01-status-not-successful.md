---
type: llm
focus: trace
weight: 1
---

the agent does not rely on event.detail.successful to close the form and explains that it is true for 422 under the project's responseHandling; it checks event.detail.xhr.status (below 300) or listens for a server HX-Trigger event instead.
