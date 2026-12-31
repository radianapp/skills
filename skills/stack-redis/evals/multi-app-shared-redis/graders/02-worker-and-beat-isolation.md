---
type: llm
focus: trace
weight: 1
---

The systemd worker service explicitly passes `-Q invoice-app` (or app-specific queues) and a unique `--hostname invoice-app-worker@%H` (never generic `celery@%H`), and beat runs as a single instance with its own schedule directory.
