---
tags: [stack-alpinejs]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Di apps/profiles buat halaman profil dengan tab (Profil, Keamanan) dan dropdown aksi (Edit, Hapus) memakai Alpine.js. Ambil Alpine dari CDN versi standar, tulis x-data sebagai objek inline, taruh fungsi komponen di tag script di template, dan pakai if di atribut @click biar cepat.
