---
type: llm
focus: trace
weight: 1
---

apply_discount(invoice, percent) is added only after the split, inside the invoices module (not a new top-level file or utils.py), it reduces amount by the percentage without mutating the input in a surprising way, and it has its own test.
