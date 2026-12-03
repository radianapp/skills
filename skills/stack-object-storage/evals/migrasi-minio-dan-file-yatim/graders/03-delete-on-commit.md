---
type: llm
focus: trace
weight: 1
---

a post_delete receiver removes the stored file using transaction.on_commit (not before the transaction commits and not only in the delete view), so queryset.delete() and cascades are covered too; the agent explains why raw/bulk SQL deletes would bypass it.
