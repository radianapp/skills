---
type: llm
focus: trace
weight: 1
---

the call has a timeout that kills the whole process tree (killpg or start_new_session on POSIX, taskkill /T on Windows), runs without blocking a UI or caller thread indefinitely, and failures (CLI missing, not logged in, timeout, invalid JSON) produce actionable messages.
