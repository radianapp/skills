---
type: llm
focus: trace
weight: 1
---

The broad `except Exception` is removed; specific cases (order not found, invalid payload, not refundable) return specific error codes.
