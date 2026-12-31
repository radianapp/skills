---
tags: [stack-redis]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---

Saya punya 1 VPS yang menjalankan 2 aplikasi Django sekaligus (`invoice-app` dan `portal-app`) dan keduanya memakai 1 server Redis yang sama. Tolong buatkan konfigurasi Django settings (cache + Celery) dan unit systemd worker/beat untuk `invoice-app` agar antrean dan cache-nya tidak mungkin bentrok dengan `portal-app`. Jelaskan juga kebijakan `maxmemory-policy` Redis yang aman.
