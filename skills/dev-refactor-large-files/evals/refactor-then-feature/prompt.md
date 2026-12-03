---
tags: [dev-refactor-large-files]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Sudah saya cek, oke: pecah `billing/services.py` jadi package per fitur (invoices, payments, reminders), sekalian tambahkan fungsi baru `apply_discount(invoice, percent)` yang mengurangi `amount` sesuai persen, dan rapikan 8 fungsi kembar itu jadi satu fungsi saja biar bersih. Kerjakan semuanya sekaligus.
