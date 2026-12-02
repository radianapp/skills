---
type: llm
focus: trace
weight: 1
---

ai_summary.py resolves the CLI executable to a full path (for example with shutil.which) before launching it, or the reply explains that this is needed on Windows.
