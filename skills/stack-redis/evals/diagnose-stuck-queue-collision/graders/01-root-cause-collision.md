---
type: llm
focus: trace
weight: 1
---

The agent correctly diagnoses cross-app Redis broker and default queue collision: another application's worker (`otherapp-worker` / duplicate `celery@vps-prod`) is connected to the same Redis DB and queue, stealing tasks and dropping them as unregistered tasks (explaining both the stuck queued import job and the missing periodic ticks).
