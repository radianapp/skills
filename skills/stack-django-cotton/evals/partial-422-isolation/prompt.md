---
tags: [stack-django-cotton]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Di apps/items buat view POST yang mengembalikan partial HTMX: baris item bila form valid dan form dengan error bila tidak valid. Pakai komponen Cotton form.field untuk tiap field, kirim form lewat context saja tanpa atribut supaya komponen membaca variabel dari view, dan teruskan atribut dari empty-state ke tombol dengan menulis {{ attrs }} di dalam tag c-ui.button.
