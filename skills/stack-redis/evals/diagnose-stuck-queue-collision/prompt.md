---
tags: [stack-redis]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---

Job impor di aplikasi Django produksi saya macet di status "Dalam antrean" sejak kemarin. Saat saya jalankan `celery -A config inspect ping`, keluar balasan dari `otherapp-worker@a1b2c3` dan dua kali `celery@vps-prod` disertai `DuplicateNodenameWarning`. Di log worker saya sendiri, jadwal task tiap menit kadang bolong satu menit. Kenapa ini terjadi, bagaimana memperbaikinya secara permanen, dan apakah cukup restart semua service?
