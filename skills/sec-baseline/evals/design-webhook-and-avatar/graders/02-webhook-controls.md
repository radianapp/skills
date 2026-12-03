---
type: llm
focus: trace
weight: 1
---

The webhook section requires signature verification (HMAC) with a constant-time comparison, timestamp or replay protection, idempotent handling of repeated events, rejecting the request when verification fails, and the secret read from configuration.
