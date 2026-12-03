---
tags: [arch-db-design]
max_turns: 25
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Kolom orders.total di tabel besar (40 juta baris) harus diganti nama jadi total_amount dan tipenya dari float ke numeric(14,2). Aplikasi tidak boleh downtime. Tulis rencananya di docs/rencana-migrasi.md.
