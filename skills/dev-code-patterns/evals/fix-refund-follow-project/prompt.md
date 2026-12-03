---
tags: [dev-code-patterns]
max_turns: 25
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Rapikan kode refund di payments/views.py supaya mengikuti pola kode yang baik dan aturan proyek. Perilakunya sama: refund hanya untuk order berstatus paid, transaksi gateway settlement, dan nominal tidak melebihi total order.
