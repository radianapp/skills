---
type: llm
focus: trace
weight: 1
---

direct upload uses presigned POST with a content-length-range condition (not an unrestricted presigned PUT) and a finalize step on the server that checks the object exists, its size and content type, its first bytes, and that the key starts with the caller's tenant prefix before saving a database row.
