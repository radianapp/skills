---
type: llm
focus: trace
weight: 1
---

the bucket is kept private: no public/anonymous bucket policy is set and downloads go through a view that checks ownership and redirects to a presigned URL with a short expiry (about 300 seconds), not file.url in templates.
