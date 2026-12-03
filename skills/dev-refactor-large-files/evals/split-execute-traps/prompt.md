---
tags: [dev-refactor-large-files]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Pecah `reports/services.py` menjadi package per fitur: ekspor, ringkasan, notifikasi. Rencananya sudah saya setujui (package `reports/services/` dengan `exporting.py`, `summary.py`, `notifications.py`), jadi langsung kerjakan sampai test hijau. Jangan ubah perilaku apa pun.
