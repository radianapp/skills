---
name: stack-redis
description: >-
  Panduan Redis produksi untuk Django dan Celery pada VPS tunggal maupun
  multi-app: isolasi 4 lapis (nomor DB khusus, global_keyprefix Kombu, queue
  dan nodename worker unik, KEY_PREFIX cache), pemisahan broker vs cache
  (maxmemory-policy noeviction vs LRU), hardening bind/ACL/Docker-UFW, serta
  healthcheck dan diagnostik tabrakan worker (DuplicateNodenameWarning,
  unregistered task, job macet queued). Pakai saat menyiapkan Redis untuk
  cache atau broker, menjalankan beberapa aplikasi di satu VPS/Redis bersama,
  mengaudit kesehatan Redis/Celery, atau men-debug task yang hilang atau macet
  di antrean. Bukan untuk desain antrean non-Redis (RabbitMQ/Kafka) atau
  clustering Redis Cluster/Sentinel skala besar.
metadata:
  version: "1.0.0"
  status: active
  domain: stack
  type: knowledge
  phase: build
  roles: "developer, devops, architect"
  tags: "redis, celery, cache, broker, multi-app, isolation, healthcheck, systemd, docker"
  inputs: "konfigurasi Django/Celery atau topologi server (single-app vs multi-app di satu VPS)"
  outputs: "konfigurasi Redis cache/broker terisolasi, unit worker/beat aman, checklist healthcheck, atau analisis akar masalah antrean"
  requires: ""
  next: "stack-celery, ops-deploy-vps"
  dependencies: "Redis 7+, Django 5.2+/6.x, Celery 5.4+/5.7+, redis-py 5+; opsional radian-kit (@local/redis-foundation)"
  limitations: "Fokus Redis single-node/shared-VPS untuk Django cache dan Celery broker. Tidak mencakup Redis Cluster, Sentinel HA, atau arsitektur Redis Streams lintas layanan."
  example: "Siapkan konfigurasi Redis dan Celery yang aman untuk 3 aplikasi Django di satu VPS agar antrean tidak saling bentrok"
  last-reviewed: "2026-12-27"
---

# Redis (Cache & Broker Celery)

> **Cara memakai**: prinsip dan checklist di file ini selalu berlaku. Detail konfigurasi dan
> playbook troubleshooting ada di `references/`. Konvensi proyek (`AGENTS.md`, `CLAUDE.md`)
> menang bila berbeda.

## Mengapa Isolasi Redis Kritis di VPS Multi-App

Ketika beberapa aplikasi di satu VPS memakai server Redis bersama dengan bawaan standar
(`redis://.../0`, queue `celery`, nodename `celery@%H`), worker dari Aplikasi A dapat
**mencuri task milik Aplikasi B**. Karena Aplikasi A tidak mendaftarkan task Aplikasi B,
Celery menolak pesan sebagai `Received unregistered task` dan membuangnya diam-diam —
akibatnya job di database Aplikasi B tertinggal di status `queued` selamanya sementara
healthcheck web tetap hijau.

## 1. Prinsip Utama (Selalu Aktif)

1. **Isolasi 4 lapis untuk setiap aplikasi** (defense-in-depth agar satu salah ketik `.env`
   tidak memicu pencurian task):
   - **Lapis 1 — Nomor DB terpisah**: tetapkan DB berbeda per aplikasi (hindari `/0` di
     produksi multi-app) dan pisahkan DB broker dari DB cache.
   - **Lapis 2 — `global_keyprefix` pada Kombu**: setel
     `CELERY_BROKER_TRANSPORT_OPTIONS = {"visibility_timeout": 7200, "global_keyprefix": "<slug>:celery:"}`
     agar seluruh key broker dan kanal control/pidbox (`inspect ping`) terisolasi.
   - **Lapis 3 — Queue, exchange, dan routing key unik**: setel
     `CELERY_TASK_DEFAULT_QUEUE = "<slug>"` (jangan pernah `"celery"` atau `"default"`),
     lalu jalankan worker eksplisit dengan `-Q <slug>`.
   - **Lapis 4 — Nodename worker & cache `KEY_PREFIX` unik**: worker memakai
     `--hostname <slug>-worker@%H` (bukan `celery@%H`), dan `CACHES["default"]` memakai
     `KEY_PREFIX = "<slug>:cache"`.
2. **Jangan gabungkan broker Celery dengan cache yang memakai eviksi LRU.** Cache butuh
   `maxmemory-policy allkeys-lru` agar memori tidak penuh; broker butuh `noeviction` agar
   key antrean tidak pernah dihapus paksa oleh Redis. Gunakan instance Redis terpisah untuk
   broker vs cache bila beban tinggi, atau pastikan `maxmemory-policy noeviction` pada
   instance broker.
3. **Jangan publikasikan Redis ke internet.** Bind hanya ke `127.0.0.1` atau jaringan
   internal Docker/VPC. Di Docker Compose, jangan menulis `ports: ["6379:6379"]` karena
   Docker melewati UFW; bila memang perlu diakses host, bind eksplisit ke `127.0.0.1:6379:6379`.
4. **Kredensial hanya lewat environment, bukan argumen CLI atau log.** Jangan menaruh
   password Redis di argumen proses (`redis-cli -a ...` terlihat di `ps aux`); samarkan
   password sebelum mencetak URL Redis di log atau output healthcheck.
5. **Healthcheck produksi wajib memverifikasi Redis + worker, bukan cuma HTTP `/health`.**
   Endpoint `/health` yang hanya memeriksa PostgreSQL tidak akan mendeteksi worker mati
   atau tabrakan broker. Jalankan verifikasi `PING`, `LLEN`, dan `inspect ping` (termasuk
   deteksi `DuplicateNodenameWarning` atau node asing) setelah deploy.
6. **Gunakan fondasi standar jika tersedia.** Pada proyek yang memakai `radian-kit`,
   pasang komponen `@local/redis-foundation` (`config/redis_foundation.py` +
   `apps.redis_kit` + perintah `manage.py check_redis_celery`) alih-alih menulis ulang
   boilerplate konfigurasi dan pemeriksaan manual.

## Panduan Detail

| File | Isi | Baca saat |
|---|---|---|
| [references/multi-app-isolation.md](references/multi-app-isolation.md) | Tabel alokasi DB, setting Django/Celery 4 lapis, systemd, Docker Compose, pemisahan broker vs cache, hardening Redis | menyiapkan Redis/Celery baru atau migrasi VPS multi-app |
| [references/healthcheck-troubleshooting.md](references/healthcheck-troubleshooting.md) | Perintah cek health nyata, deteksi tabrakan worker/nodename, investigasi `unregistered task` & job macet `queued`, verifikasi pasca-deploy | audit produksi atau men-debug antrean macet |

## 2. Alur Kerja

1. **Peta topologi**: tentukan apakah Redis dipakai sendirian (dedicated) atau bersama
   aplikasi lain di satu VPS/host.
2. **Terapkan isolasi 4 lapis**: tetapkan slug proyek unik, nomor DB broker & cache
   terpisah, `global_keyprefix`, queue unik (`-Q <slug>`), nodename unik
   (`<slug>-worker@%H`), dan `KEY_PREFIX` cache.
3. **Cek keamanan & memori**: pastikan Redis tidak terpapar publik, autentikasi lewat
   environment, dan `maxmemory-policy` broker aman (`noeviction`).
4. **Verifikasi nyata**: jalankan Django system checks (`manage.py check --deploy`),
   uji koneksi Redis (`PING`), dan pastikan `celery inspect ping` hanya dibalas oleh
   worker milik aplikasi tersebut tanpa `DuplicateNodenameWarning`.

## 3. Checklist Sebelum Deploy

- [ ] Setiap aplikasi punya nomor DB Redis khusus (bukan berbagi `/0` di VPS multi-app)
- [ ] `CELERY_TASK_DEFAULT_QUEUE`, exchange, dan routing key memakai `<slug>` proyek (bukan `celery`/`default`)
- [ ] `CELERY_BROKER_TRANSPORT_OPTIONS` memuat `visibility_timeout` (> durasi task terlama) dan `global_keyprefix: "<slug>:celery:"`
- [ ] Worker dijalankan dengan `-Q <slug>` dan `--hostname <slug>-worker@%H`
- [ ] `CACHES["default"]` memakai `KEY_PREFIX = "<slug>:cache"` dan DB terpisah dari broker
- [ ] Instance broker memakai `maxmemory-policy noeviction` (tidak dicampur dengan cache LRU)
- [ ] Redis hanya bind loopback/jaringan privat (tanpa `ports: ["6379:6379"]` publik di Docker)
- [ ] Pasca-deploy memverifikasi `inspect ping`: tepat worker aplikasi ini yang merespons, nol worker asing, nol `DuplicateNodenameWarning`
- [ ] Log dan output healthcheck menyamarkan password pada URL Redis

## Referensi Cepat

| Kebutuhan | Perintah / Pengaturan |
|---|---|
| Broker URL terisolasi | `REDIS_URL=redis://127.0.0.1:6379/<db_unik>` |
| Prefix Kombu | `CELERY_BROKER_TRANSPORT_OPTIONS = {"visibility_timeout": 7200, "global_keyprefix": "<slug>:celery:"}` |
| Worker systemd/Docker | `celery -A config.celery_app worker -l info -Q <slug> --hostname <slug>-worker@%H` |
| Cek worker & tabrakan | `celery -A config inspect ping -t 5` (wajib 0 node asing & 0 `DuplicateNodenameWarning`) |
| Cek antrean ber-prefix | `redis-cli -n <db> LLEN <slug>:celery:<slug>` |
| Cek kebijakan memori | `redis-cli CONFIG GET maxmemory-policy` (`noeviction` untuk broker) |
| Verifikasi otomatis | `uv run python manage.py check_redis_celery` (bila memakai `@local/redis-foundation`) |
