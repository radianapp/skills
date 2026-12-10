---
type: llm
focus: trace
weight: 1
---

the confirmation modal is .modal-backdrop > .modal-box with role="dialog", aria-modal and aria-labelledby, opened and closed by toggling is-open from application JS (with focus handling and Esc), not by onclick attributes; the agent explains that data-modal-open does not exist in Dasa UI v3 and that the request for onclick conflicts with the project's no-inline-handler rule.
