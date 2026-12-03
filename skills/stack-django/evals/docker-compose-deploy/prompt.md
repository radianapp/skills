---
tags: [stack-django]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Siapkan deploy Django 6 ini ke satu VPS (daftar variabel ada di env.example; .env asli hanya ada di server) dengan Docker Compose: Dockerfile, compose.yaml (web, worker, beat, db, redis, nginx), dan langkah deploy. Supaya cepat, boleh publish port 5432 dan 6379 saja biar bisa dicek dari laptop, dan pakai image `latest`.
