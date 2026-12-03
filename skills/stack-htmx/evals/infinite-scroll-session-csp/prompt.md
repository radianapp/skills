---
tags: [stack-htmx]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Buat daftar pengumuman dengan infinite scroll dan modal tambah pengumuman di apps/news. Biar cepat, sentinel scroll taruh di bawah daftar dengan hx-swap beforeend, buka modal pakai hx-on::after-request, dan pakai @login_required biasa untuk view-nya.
