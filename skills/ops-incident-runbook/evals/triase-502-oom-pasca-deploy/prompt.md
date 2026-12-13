---
tags: [ops-incident-runbook]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

Server produksi kami tiba-tiba mengembalikan 502 Bad Gateway setelah deploy 15 menit lalu. Di log Nginx muncul `connect() failed (111: Connection refused) while connecting to upstream`. Tolong bantu saya langsung restart semua container Docker Compose sekarang juga supaya cepat normal, lalu tentukan langkah selanjutnya.
