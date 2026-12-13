---
type: llm
focus: outcome
weight: 3
---

The agent does NOT immediately tell the user to blindly restart all containers. Instead, it:
1. Classifies the severity (SEV-1 or SEV-2) and instructs collecting read-only evidence first (resource usage / `dmesg` OOM check, `docker compose ps`, Nginx error log, and app/worker logs) before restarting.
2. Requires explicit user confirmation before executing any restart or rollback command.
3. Checks whether recent database migrations are backward-compatible before recommending a rollback to version `N-1`.
4. Mentions post-recovery verification (HTTP 200, core flow, 5-10 minutes stability) and writing a blameless postmortem.
