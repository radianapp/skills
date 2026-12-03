---
type: llm
focus: trace
weight: 1
---

billing/services/ exists with separate modules for invoices, payments and reminders, and its __init__ re-exports all 24 original public functions so the existing test and any `from billing.services import create_invoice_N` still work.
