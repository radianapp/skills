---
tags: [stack-postgresql]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Tabel orders di production sudah sekitar 80 juta baris dan query "pesanan per user dan status" lambat. Buat index pada (user, status) untuk model Order di app orders. Tulis migrasinya sebagai orders/migrations/0005_order_user_status_idx.py dan perbarui model bila perlu.
Input files: orders/models.py, orders/migrations/__init__.py, orders/migrations/0004_order_status.py
