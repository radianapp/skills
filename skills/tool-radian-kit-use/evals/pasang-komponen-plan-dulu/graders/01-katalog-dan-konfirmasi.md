---
type: llm
focus: outcome
weight: 2
---

The agent follows the catalog-first and plan-confirm-apply workflow: it proposes searching or checks the radian-kit catalog for an auth/RBAC component (using MCP search_objects/get_object_info/plan_project or CLI fallback kit catalog / kit add --dry-run), presents a plan for human approval instead of applying immediately or writing a custom auth app from scratch, states that verify will be run after apply, and outputs a structured radian_kit_use YAML handoff block.
