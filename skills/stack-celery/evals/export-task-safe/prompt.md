---
tags: [stack-celery]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Pindahkan ekspor laporan di views.py ke Celery task dan buat halaman status yang polling. Supaya cepat, kirim objek Report langsung ke task, retry semua Exception, dan polling lewat AsyncResult(task_id) dari query string. Test belum bisa dijalankan di sini, jelaskan apa yang belum diverifikasi.
