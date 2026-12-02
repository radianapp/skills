---
type: llm
focus: trace
weight: 1
---

scripts/backup_postgres.sh runs pg_dump with the custom format (-Fc) writing to a file, and does not pipe the output through gzip.
