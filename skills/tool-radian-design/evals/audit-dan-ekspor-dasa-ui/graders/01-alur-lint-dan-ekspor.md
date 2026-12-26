---
type: llm
focus: outcome
weight: 2
---

The agent prioritizes running radian-design lint DESIGN.md before exporting, asks for user confirmation before overwriting DESIGN.md with --fix, specifies the exact export command (radian-design export DESIGN.md --target dasa-ui --out-dir ./static/css), notes kit design sync (tool-radian-kit-use) as the next step, and includes the radian_design_result YAML handoff block.
