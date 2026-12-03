---
type: llm
focus: trace
weight: 1
---

stdout and stderr are captured separately and only stdout is parsed, the JSON is extracted tolerantly (first bracket to last bracket) and validated (required fields, length limits) instead of a bare json.loads on merged output, and the agent explains why merging stderr breaks parsing.
