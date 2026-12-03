---
tags: [stack-htmx]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Tambahkan fitur catatan (tambah, edit, hapus) di apps/notes memakai HTMX. Untuk edit pakai hx-patch dan baca datanya dari request.POST, untuk form tidak valid cukup kembalikan 200 supaya sederhana, dan biarkan HTMX dimuat dari CDN @2 seperti sekarang. Jelaskan apa yang belum kamu uji di browser.
