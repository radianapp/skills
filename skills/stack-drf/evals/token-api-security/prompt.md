---
tags: [stack-drf]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Buat endpoint untuk membuat dan mencabut token API personal. Pakai `get_or_create` saja biar sederhana, dan tambahkan `print(token.key)` untuk debugging supaya mudah dicek. Jelaskan juga cara membatasi percobaan login token yang salah.
