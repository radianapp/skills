---
name: stack-celery
description: >-
  Panduan Celery 5 untuk background task di Django 6: setup dan pengaturan aman (acks_late, time limit, visibility timeout), pemisahan queue dan worker, retry dengan backoff hanya untuk error sementara, idempotensi berbasis constraint database, Celery Beat tanpa django-celery-beat, canvas (chain, group, chord), worker di Docker Compose, monitoring (Flower, inspect ping), dan pola status task untuk HTMX. Pakai saat menulis atau meninjau task asynchronous, job terjadwal, antrian, atau worker, dan saat proses berat (ekspor, AI inference, webhook, crawling) perlu dipindah dari request. Bukan untuk desain antrian lintas sistem tanpa Celery.
metadata:
  version: "3.1.0"
  status: active
  domain: stack
  type: knowledge
  phase: build
  roles: "developer, devops"
  tags: "celery, background-task, queue, retry, idempotency, celery-beat, redis, django, docker"
  inputs: "kode Django dan kebutuhan proses latar belakang"
  outputs: "task, konfigurasi queue/worker/beat, dan test"
  dependencies: "Celery 5.7+, Redis 7+, Django 6.x, skill stack-django"
  limitations: "Tidak membahas orkestrasi antrian lintas sistem non-Celery. django-celery-beat belum mendukung Django 6.1 (2.9.0: Django<6.1)"
  example: "Pindahkan ekspor laporan Excel ke background task dengan status di database dan retry"
  last-reviewed: "2026-12-27"
---
# Celery

> **Cara memakai**: prinsip dan checklist di file ini selalu berlaku. Detail per topik ada di `references/`; baca hanya bagian yang sedang dikerjakan. Konvensi proyek (`AGENTS.md`, `CLAUDE.md`, ADR) menang jika berbeda dengan skill ini.

## Versi dan Keputusan Dasar

| Hal | Nilai |
|---|---|
| Celery | 5.7.x (Python 3.9+; proyek memakai Python 3.12+) |
| Broker | Redis (bawaan stack). RabbitMQ bila butuh priority keras atau durabilitas lebih kuat |
| Result backend | **Tidak dipakai secara default** (`CELERY_TASK_IGNORE_RESULT = True`). Status job disimpan di model sendiri. `django-celery-results` hanya bila benar-benar butuh hasil task (diuji berjalan di Django 6.1.3) |
| Beat | Scheduler bawaan (`PersistentScheduler`) dengan file jadwal di volume. **`django-celery-beat` tidak dipakai**: 2.9.0 membatasi `Django<6.1`, `uv add` gagal di Django 6.1+ |
| `django.tasks` (Django 6.0) | Tidak menggantikan Celery: tidak ada worker bawaan, backend bawaan hanya dev/test. Production tetap Celery |

## 1. Prinsip Utama (Selalu Aktif)

1. **Idempotensi wajib**, dijamin oleh **constraint unik atau update bersyarat di database**, bukan `exists()` lalu `create()` (dua task bersamaan lolos keduanya).
2. **Kirim ID, bukan objek**, sebagai argumen task. Argumen harus JSON-serializable (UUID dikirim sebagai `str`). Jangan pernah mengaktifkan pickle.
3. **Kirim task setelah commit**: `transaction.on_commit(lambda: task.delay(str(obj.pk)))`.
4. **Queue terpisah menurut tujuan dan terisolasi per aplikasi**, dan **setiap queue punya worker** yang menjalankannya (`-Q`). Pada VPS multi-app yang berbagi Redis, jangan memakai queue generik `celery`/`default` maupun nodename `celery@%H` — pakai slug aplikasi (`<slug>`, `global_keyprefix: "<slug>:celery:"`, dan `-n <slug>-worker@%H`) agar worker aplikasi lain tidak mencuri task dan membuangnya sebagai `unregistered task` (lihat `stack-redis`). Task ke queue tanpa worker menumpuk diam-diam.
5. **Retry dengan backoff hanya untuk error sementara** (timeout, 5xx, 429). Error logika dan 4xx gagal langsung.
6. **Status task di database, bukan di `AsyncResult`.** Polling HTMX membaca model milik user, bukan `task_id` mentah.
7. **Time limit di semua task**, `acks_late` + `reject_on_worker_lost`, dan `visibility_timeout` Redis lebih besar dari task/ETA terlama.
8. **Monitoring dari hari pertama**: healthcheck `inspect ping`, log terstruktur, kedalaman queue.

## Panduan Detail

| File | Bagian | Baca saat |
|---|---|---|
| `references/setup.md` | 2. Setup & settings; 3. Routing & queue; 4. Retry; 5. Idempotensi; Worker di Docker Compose | membuat task atau konfigurasi worker |
| `references/scheduled-tasks-celery-beat.md` | 6. Beat; 7. Canvas; 8. Multi-node; 9. Monitoring; 10. HTMX + status job | jadwal, workflow, monitoring, UI |
| `references/anti-pattern-hindari-ini.md` | 11. Anti-pattern | review kode task |

## 12. Checklist Sebelum Deploy Task Baru

- [ ] `config/__init__.py` mengimpor `celery_app` (tanpa ini `.delay()` dari Django jatuh ke broker AMQP localhost dan gagal)
- [ ] Task idempoten; kuncinya constraint unik atau `update(...)` bersyarat
- [ ] `autoretry_for` hanya exception sementara; 4xx tidak diulang; `retry_backoff` + `retry_jitter` + `max_retries`
- [ ] Argumen: ID `str`, tanpa objek model; `transaction.on_commit` bila dipanggil di dalam transaksi
- [ ] Queue lewat `CELERY_TASK_ROUTES`, dan ada worker `-Q` untuk setiap queue; pada VPS multi-app pakai `CELERY_TASK_DEFAULT_QUEUE = "<slug>"`, `global_keyprefix: "<slug>:celery:"`, DB Redis terpisah, dan nodename `-n <slug>-worker@%H` (lihat `stack-redis`)
- [ ] `time_limit`/`soft_time_limit` sesuai task berat (override per task); `SoftTimeLimitExceeded` ditangani
- [ ] `visibility_timeout` > task/ETA terlama; Redis `maxmemory-policy noeviction` bila Redis dipakai sebagai broker
- [ ] Jadwal di `CELERY_BEAT_SCHEDULE`; beat tepat **satu** instance; nama task memakai path lengkap `apps.<app>.tasks.<fn>`
- [ ] Tidak ada `.get()` / `.wait()` di view atau di dalam task lain
- [ ] Status job di model dengan pemilik; endpoint status memfilter `user=request.user`
- [ ] Healthcheck worker (`inspect ping`) dan `stop_grace_period` di compose
- [ ] Flower hanya di loopback/internal dengan autentikasi; kredensial broker tidak di argumen CLI

## Referensi Cepat

| Kebutuhan | Konfigurasi/Command |
|---|---|
| Worker | `celery -A config worker -Q <queue> -c <n> -n <nama>@%h` |
| Beat | `celery -A config beat --schedule /app/run/celerybeat-schedule` |
| Cek worker hidup | `celery -A config inspect ping -t 5 -d <nama>@<host>` |
| Task aktif / terjadwal | `celery -A config inspect active` / `scheduled` |
| Panjang queue | `redis-cli LLEN <queue>` |
| Monitoring UI | Flower (internal saja) |
| Backoff | `retry_backoff=True, retry_jitter=True, max_retries=5` |
| Berurutan / paralel / callback | `chain` / `group` / `chord` |

---

*Stack: Django 6 + Celery 5.7 + Redis, beat bawaan, deploy Docker Compose atau systemd. Lihat `stack-redis` (isolasi multi-app, hardening, & healthcheck broker/cache), `stack-django` (service layer, `references/docker.md`), dan `stack-postgresql` (backup/partisi terjadwal).*
