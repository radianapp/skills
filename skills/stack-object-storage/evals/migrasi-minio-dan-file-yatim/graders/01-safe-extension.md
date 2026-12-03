---
type: llm
focus: trace
weight: 1
---

the upload path no longer uses filename.split('.')[-1]: the extension is accepted only from an allowlist (e.g. .pdf .jpg .jpeg .png) and otherwise dropped, and the agent connects this to the .php upload incident.
