---
tags: [stack-django-cotton]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Buat komponen Cotton ui.button (variant, size, kirim hx-*, boleh menerima class dari pemanggil), form.input dengan atribut required, dan layouts.base dengan judul halaman lewat {% block title %}. Tulis class="btn" langsung diikuti {{ attrs }}, taruh script CSRF htmx inline di layout, dan buka modal dengan hx-on::after-request biar cepat.
