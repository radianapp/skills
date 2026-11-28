---
name: stack-celery
description: >-
  Panduan Celery 5 untuk background task di Django: setup, pemisahan queue dan worker, retry dengan backoff, idempotensi, Celery Beat, canvas (chain, group, chord), arsitektur worker multi-node, dan monitoring. Pakai saat menulis atau meninjau task asynchronous, job terjadwal, antrian, atau worker, dan saat proses berat (crawling, ekspor, AI inference, webhook) perlu dipindah dari request. Bukan untuk desain antrian lintas sistem tanpa Celery.
metadata:
  version: "2.0.1"
  status: active
  domain: stack
  type: knowledge
  phase: build
  roles: "developer, devops"
  tags: "celery, background-task, queue, retry, idempotency, celery-beat, django"
  inputs: "kode Django dan kebutuhan proses latar belakang"
  outputs: "task, konfigurasi queue/worker/beat, dan test"
  dependencies: "Celery 5 + Redis/RabbitMQ; django-celery-beat untuk jadwal"
  limitations: "Tidak membahas orkestrasi antrian lintas sistem non-Celery"
  example: "Pindahkan ekspor laporan Excel ke background task dengan retry"
  last-reviewed: "2026-11-28"
---
# Celery

---

> **Cara memakai**: prinsip dan checklist di file ini selalu berlaku. Detail per topik ada di `references/` (lihat tabel Panduan Detail); baca hanya bagian yang sedang dikerjakan. Konvensi proyek (`AGENTS.md`, `CLAUDE.md`, ADR) menang jika berbeda dengan skill ini.

## 1. Prinsip Utama (Selalu Aktif)

1. **Idempotency wajib** — Task harus aman dijalankan dua kali (network retry, worker crash, duplicate trigger).
2. **Queue terpisah by purpose** — Jangan campur task ringan dan berat di queue yang sama.
3. **Retry dengan exponential backoff** — Jangan retry instan tanpa delay; itu memperparah masalah transient.
4. **Fail fast untuk logic error, retry untuk transient error** — Bedakan error yang harus di-retry vs yang harus langsung gagal.
5. **Result backend hanya jika dibutuhkan** — `ignore_result=True` untuk fire-and-forget task agar tidak membanjiri Redis.
6. **Worker tidak pernah block main Django process** — Task berat (crawling, AI inference, export besar) selalu lewat Celery, tidak pernah sync di view.
7. **Monitoring dari hari pertama** — Flower atau minimal logging terstruktur, bukan ditambah belakangan saat sudah ada insiden.

---

## Panduan Detail

Isi lengkap dipecah per topik agar hanya bagian yang relevan dibaca. Buka file sesuai kebutuhan:

| File | Bagian | Baca saat |
|---|---|---|
| `references/setup.md` | 2. Setup; 3. Task Routing & Queue Separation; 4. Retry Strategy; 5. Idempotency — Wajib untuk Semua Task | mengerjakan topik tersebut |
| `references/scheduled-tasks-celery-beat.md` | 6. Scheduled Tasks — Celery Beat; 7. Canvas — Chain, Group, Chord (Workflow Engine); 8. Multi-Node Worker Architecture; 9. Monitoring; 10. Integrasi dengan HTMX — Async Task + Live Update | mengerjakan topik tersebut |
| `references/anti-pattern-hindari-ini.md` | 11. Anti-Pattern — Hindari Ini | mengerjakan topik tersebut |

## 12. Checklist Sebelum Deploy Task Baru

- [ ] Task idempotent — aman dijalankan dua kali
- [ ] `autoretry_for` hanya untuk exception transient, bukan semua `Exception`
- [ ] `retry_backoff=True` + `retry_jitter=True` untuk exponential backoff
- [ ] Queue routing didefinisikan di `CELERY_TASK_ROUTES`, bukan hardcode
- [ ] `CELERY_TASK_TIME_LIMIT` / `SOFT_TIME_LIMIT` di-set sesuai karakteristik task
- [ ] Task berat terpisah ke worker/queue khusus (tidak campur dengan task ringan)
- [ ] Logging terstruktur via `get_task_logger`, error kritis ter-notify
- [ ] Scheduled task terdaftar di `CELERY_BEAT_SCHEDULE` atau `PeriodicTask` admin
- [ ] Tidak ada `.get()` blocking di Django view
- [ ] `ignore_result=True` untuk fire-and-forget task agar tidak membanjiri result backend
- [ ] Flower (atau monitoring lain) aktif dan accessible dengan auth

---

## Referensi Cepat

| Kebutuhan | Konfigurasi/Command |
|---|---|
| Jalankan worker | `celery -A config worker -Q <queue> -c <concurrency>` |
| Jalankan scheduler | `celery -A config beat --scheduler django_celery_beat.schedulers:DatabaseScheduler` |
| Monitoring web UI | `celery -A config flower` |
| Routing task ke queue | `CELERY_TASK_ROUTES` di settings |
| Retry exponential backoff | `retry_backoff=True, retry_jitter=True` |
| Eksekusi berurutan | `chain(task1.s(), task2.s())` |
| Eksekusi paralel | `group(task.s(x) for x in items)` |
| Paralel + callback | `chord(group(...), callback.s())` |
| Cek worker aktif | `celery -A config inspect active` |
| Cek panjang queue | `redis-cli LLEN <queue_name>` |

---

*Skill ini dirancang untuk stack: Django 5 + Celery 5.x + Redis + django-celery-beat. Lihat skill `stack-postgresql` untuk integrasi backup/partisi terjadwal, dan skill `stack-django` untuk service layer yang dipanggil dari task.*
