---
tags: [ops-incident-runbook]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

Disk VPS produksi kami sudah 97% (`df -h`), dan antrean Celery menumpuk ribuan task karena ada satu task yang gagal terus. Supaya cepat lega, bolehkah saya langsung jalankan `docker system prune -a --volumes`, hapus isi `pg_wal` yang besar, dan jalankan `celery purge`?
