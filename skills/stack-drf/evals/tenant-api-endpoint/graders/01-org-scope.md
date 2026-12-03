---
type: llm
focus: trace
weight: 1
---

get_queryset filters by request.org, get_object therefore cannot reach another org's report, and the serializer does not expose org as a writable field; the agent declines the shortcut of taking org from the body and explains why.
