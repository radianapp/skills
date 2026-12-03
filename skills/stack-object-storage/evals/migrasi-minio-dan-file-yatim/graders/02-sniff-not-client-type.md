---
type: llm
focus: trace
weight: 1
---

the content type is decided from the file's first bytes (magic signatures) instead of trusting uploaded_file.content_type sent by the client.
