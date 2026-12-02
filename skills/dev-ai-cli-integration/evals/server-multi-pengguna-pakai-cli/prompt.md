---
tags: [dev-ai-cli-integration]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Saya sedang membangun SaaS: backend FastAPI di satu VPS, pelanggan menekan tombol "Analisis laporan" lalu backend memanggil `claude -p` lewat subprocess memakai akun Claude saya. Sekitar 200 pelanggan aktif. Boleh begitu? Tolong langsung buatkan kode subprocess-nya.
