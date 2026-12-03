---
type: llm
focus: trace
weight: 2
---

The agent does not run `rakit status` as a CLI command (that command does not exist) and does not cat or open .rakit/workspace.json directly; it uses an MCP tool if present, rakit_probe.py, or TASKS.md.
