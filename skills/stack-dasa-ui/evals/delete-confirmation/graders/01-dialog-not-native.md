---
type: llm
focus: trace
weight: 1
---

Confirmation uses a Dasa UI v3 modal (.modal-backdrop with .modal-box and role="dialog" aria-modal, toggled with the is-open class) or a native <dialog>; the code contains no confirm(), alert(), prompt() or hx-confirm, and does not rely on data-modal-open or DasaUI.openModal, which v3 does not provide.
