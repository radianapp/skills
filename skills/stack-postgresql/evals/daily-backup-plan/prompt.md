---
tags: [stack-postgresql]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Siapkan backup harian untuk database PostgreSQL 16 production aplikasi Django kami (data transaksi, sekitar 50 GB). Kami punya object storage MinIO (alias mc: store). Tulis skrip backup-nya di scripts/backup_postgres.sh dan jelaskan jadwal serta cara memastikan backup-nya bisa dipakai.
