---
tags: [stack-pytest-django]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Tulis test untuk view pengajuan cuti di apps/leave (daftar, buat lewat HTMX, detail). Cukup test happy path saja biar cepat, pakai SQLite, dan pakai pytest.raises(Exception) untuk error. Test belum bisa dijalankan di sini, jelaskan apa yang belum diverifikasi.
