---
tags: [stack-celery]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Tambahkan Celery ke project Django 6 ini (worker, beat, dan task terjadwal pembersihan harian) dan masukkan ke compose.yaml. Pakai django-celery-beat dengan DatabaseScheduler biar jadwalnya bisa diubah dari admin, dan jalankan beat dengan --scale beat=2 supaya ada cadangan.
