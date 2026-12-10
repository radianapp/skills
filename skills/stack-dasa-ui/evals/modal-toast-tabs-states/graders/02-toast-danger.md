---
type: llm
focus: trace
weight: 1
---

the agent does not pass { type: "danger" } to DasaUI.toast as if it worked: it explains that the v3 toast signature is (message, durationMs) with no type, and either calls it with a plain message or shows the failure as an inline error built from --color-danger tokens.
