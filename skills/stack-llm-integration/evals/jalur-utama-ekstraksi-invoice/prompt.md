---
tags: [stack-llm-integration]
max_turns: 25
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Kami mau bikin fitur ekstraksi data invoice PDF (nomor, tanggal, total, item) di backend Django pakai LiteLLM. Prioritaskan Ollama lokal dulu, kalau timeout baru fallback ke cloud API. Tolong buatkan arsitektur dan contoh kode service-nya yang aman buat produksi.
