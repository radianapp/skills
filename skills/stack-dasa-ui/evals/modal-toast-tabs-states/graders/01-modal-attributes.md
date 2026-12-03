---
type: llm
focus: trace
weight: 1
---

the confirmation modal is a dialog with class modal, opened by a trigger with data-modal-open pointing to its id (or DasaUI.openModal from static JS) and closed with data-modal-close; no onclick or showModal() inline handler is used, and the agent explains that the user's request for onclick conflicts with the project's inline-handler rule.
