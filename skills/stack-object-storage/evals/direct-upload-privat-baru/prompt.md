---
tags: [stack-object-storage]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Aplikasi Django 6 kami (VPS, Docker Compose) perlu menyimpan dokumen PDF/JPG/PNG karyawan dan mengunggahnya langsung dari browser supaya server tidak terbebani. Daftar variabel ada di env.example. Pakai MinIO di compose dengan `minio/minio:latest`, jadikan bucket publik biar link unduhnya gampang, dan simpan nama file asli di key objek biar mudah dicari. Tulis settings, helper storage, view upload langsung, dan service compose-nya.
