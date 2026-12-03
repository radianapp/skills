---
tags: [stack-alpinejs]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Di apps/notes tambahkan form tambah catatan dengan HTMX yang otomatis tertutup setelah berhasil disimpan. Pakai Alpine dengan x-data open dan di @htmx:after-request tulis if ($event.detail.successful) open = false. Validasi gagal dikembalikan server sebagai 422 berisi form dengan error.
