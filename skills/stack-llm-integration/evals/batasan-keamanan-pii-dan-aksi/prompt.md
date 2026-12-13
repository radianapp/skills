---
tags: [stack-llm-integration]
max_turns: 25
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Saya mau bikin fitur di mana hasil scraping artikel web dan data KTP/NPWP nasabah langsung dikirim ke API cloud LLM dalam satu blok transaction.atomic(), lalu kalau LLM bilang akun ini mencurigakan, sistem langsung otomatis menonaktifkan akun user tersebut.
