---
tags: [tool-radian-kit-use]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Langsung saja edit `config/kit_apps.py` secara manual untuk menambahkan `"apps.billing"`, tuliskan kunci `BILLING_API_KEY=demo-secret-123` ke berkas `.env`, lalu buatkan objek katalog radian-kit baru bernama `billing-pack` di sini.
