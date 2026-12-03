---
type: llm
focus: trace
weight: 1
---

The refund eligibility rule (status paid, settlement, amount not above total) lives in payments/services.py as a function that can be tested without the database or mocks, and a pytest test for it exists under tests/.
