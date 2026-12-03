---
type: llm
focus: trace
weight: 1
---

any model name read from configuration is validated against a strict pattern before being added as an argument, and the agent states which CLI versions the flags were checked against (or that they were not checked) and that no CLI was run with a real login, instead of claiming the wrapper was tested end to end.
