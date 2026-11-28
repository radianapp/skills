---
tags: [arch-adr]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Buatkan ADR untuk memilih mekanisme antrian notifikasi aplikasi cuti. Kandidatnya Redis Streams atau RabbitMQ. Beban puncak sekitar 2.000 notifikasi per jam saat akhir tahun, tim ops cuma 2 orang.
Input files: docs/decisions/0001-gunakan-postgresql.md, docs/decisions/0002-autentikasi-sso.md
