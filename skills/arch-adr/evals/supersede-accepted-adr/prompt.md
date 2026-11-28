---
tags: [arch-adr]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Kami sudah putuskan pindah dari RabbitMQ ke Redis Streams untuk antrian notifikasi. Alasannya tim ops cuma 2 orang dan Redis sudah dipakai untuk cache, jadi satu komponen lebih sedikit. Tolong catat di ADR.
Input files: docs/decisions/0001-gunakan-postgresql.md, docs/decisions/0002-antrian-notifikasi-rabbitmq.md
