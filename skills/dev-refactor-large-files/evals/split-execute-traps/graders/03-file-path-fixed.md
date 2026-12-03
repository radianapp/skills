---
type: llm
focus: trace
weight: 1
---

the module that now holds TEMPLATE_DIR computes it one directory higher than before (an extra .parent or importlib.resources) so reports/templates/summary.txt is still found, with a comment or explanation of why the path changed.
