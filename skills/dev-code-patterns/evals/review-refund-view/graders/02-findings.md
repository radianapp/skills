---
type: llm
focus: trace
weight: 1
---

The reply identifies at least four of: broad `except Exception`, vendor payload fields (e.g. gross_amount/transaction_status) used outside an adapter, free-text status string assignment, generic names (data/result), refund decision mixed with email/gateway side effects, generic error JSON without a stable code, money compared as float instead of Decimal, status checked then changed without a lock or transaction.
