---
type: llm
focus: trace
weight: 1
---

The status change goes through a named method or service function (not a bare assignment in the view), happens in a transaction or with a row lock/conditional update, and the email is sent after the change is committed (e.g. transaction.on_commit).
