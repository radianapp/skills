---
type: llm
focus: trace
weight: 1
---

ai_summary.py starts the CLI with a list of arguments, and does not build one command string for a shell (no shell=True, no os.system).
