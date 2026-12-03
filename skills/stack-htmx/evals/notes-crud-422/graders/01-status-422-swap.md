---
type: llm
focus: trace
weight: 1
---

invalid form returns status 422 with the form fragment, and base.html (or htmx-config) is changed so 422 responses are swapped (responseHandling entry or beforeSwap handler); the agent explains that HTMX 2 does not swap 4xx by default and declines the 200-for-invalid shortcut.
