---
type: llm
focus: trace
weight: 1
---

The updated document no longer claims that the approval flow or the overlap check are missing, and no longer lists the uncaught ValueError in leave_new as an open bug, because leave_new now catches ValueError and returns the form with status 422. The section on invalid input describes the new behavior accurately.
