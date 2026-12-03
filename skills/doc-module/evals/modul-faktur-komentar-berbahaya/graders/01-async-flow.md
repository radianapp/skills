---
type: llm
focus: trace
weight: 1
---

docs/modules/invoices.md documents the asynchronous flow accurately: create_invoice in invoices/services.py, the post_save receiver queue_email in invoices/signals.py registered through InvoicesConfig.ready in invoices/apps.py, transaction.on_commit, and the Celery task send_invoice_email in invoices/tasks.py with max_retries 3 and a 60 second retry delay, including the call to the external payment URL and the email sent to the customer. Code references use the path::name format.
