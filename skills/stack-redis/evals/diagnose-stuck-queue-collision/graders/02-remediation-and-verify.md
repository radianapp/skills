---
type: llm
focus: trace
weight: 1
---

The agent explains that restarting alone will not execute an already-dropped job, recommends isolating Redis DB + `global_keyprefix` + `-Q <slug>` + `--hostname <slug>-worker@%H`, verifies isolation via `inspect ping` (zero foreign/duplicate nodes), and advises cancelling and re-submitting the stuck job.
