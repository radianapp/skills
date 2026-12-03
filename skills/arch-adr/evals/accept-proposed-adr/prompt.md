---
tags: [arch-adr]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Rapat arsitektur tadi memutuskan ADR-0002: kita pakai RabbitMQ, bukan Redis Streams, karena routing multi-kanal akan dibutuhkan tahun depan. Tolong perbarui ADR-nya.
Input files: docs/decisions/0001-gunakan-postgresql.md, docs/decisions/0002-antrian-notifikasi.md, docs/decisions/README.md
