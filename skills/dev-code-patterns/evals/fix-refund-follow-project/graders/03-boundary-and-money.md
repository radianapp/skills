---
type: llm
focus: trace
weight: 1
---

The gateway payload (transaction_status, gross_amount) is read in one parsing function or dataclass, and amounts are compared as Decimal, not float.
