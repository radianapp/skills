# Redis: Isolasi 4 Lapis untuk VPS Multi-App & Hardening

## 1. Masalah Klasik di VPS Multi-App

Pada VPS yang menjalankan 2–5 aplikasi Django/FastAPI (gabungan bare-metal systemd dan
Docker Compose) di atas satu server Redis:

- Aplikasi A dan Aplikasi B sama-sama memakai `REDIS_URL=redis://.../0`, queue bawaan
  `celery`, dan nodename `celery@%H`.
- Saat Aplikasi A mengirim `importer.run_import`, worker Aplikasi B bisa mengambilnya lebih
  dulu, gagal dengan `Received unregistered task`, lalu membuang task tersebut.
- Pada `celery inspect ping`, muncul `DuplicateNodenameWarning` dan node aplikasi lain ikut
  menjawab — tanda pasti broker tercampur.

## 2. Desain Isolasi 4 Lapis (Defense-in-Depth)

Terapkan keempat lapis sekaligus agar salah konfigurasi di satu tempat tetap tertahan oleh
lapis lainnya:

| Lapis | Pengaturan | Nilai yang Benar | Nilai yang Dihindari |
|---|---|---|---|
| 1. DB Index | `REDIS_BROKER_DB` / `REDIS_CACHE_DB` | Unik per app (mis. app A: `1/2`, app B: `3/4`, app C: `5/6`) | Semua app di `/0` |
| 2. Kombu Prefix | `CELERY_BROKER_TRANSPORT_OPTIONS["global_keyprefix"]` | `"<slug>:celery:"` | Kosong (`""`) |
| 3. Queue & Routing | `CELERY_TASK_DEFAULT_QUEUE`, `-Q` | `"<slug>"` (atau `<slug>-fast`, `<slug>-heavy`) | `"celery"`, `"default"` |
| 4. Nodename & Cache | `--hostname`, `CACHES["default"]["KEY_PREFIX"]` | `<slug>-worker@%H` & `"<slug>:cache"` | `celery@%H`, `KEY_PREFIX` kosong |

### Contoh Registri Alokasi DB di VPS Bersama

Catat pemetaan DB per aplikasi di dokumentasi infrastruktur VPS (bukan di skill generik):

```text
DB 0  : DILARANG untuk produksi (cadangan / uji cepat lokal saja)
DB 1  : app-alpha (Celery broker)
DB 2  : app-alpha (Django cache)
DB 3  : app-beta  (Celery broker)
DB 4  : app-beta  (Django cache)
```

Redis bawaan menyediakan 16 database (`0`–`15`). Jika aplikasi di satu server melebihi 7
aplikasi, jalankan instance Redis terpisah per kelompok layanan atau gunakan ACL +
`global_keyprefix` + instance khusus broker.

## 3. Contoh Konfigurasi Django 5.2+/6.x

```python
# config/settings/base.py
PROJECT_SLUG = "billing-app"

REDIS_BROKER_URL = env("REDIS_BROKER_URL", default="redis://127.0.0.1:6379/1")
REDIS_CACHE_URL = env("REDIS_CACHE_URL", default="redis://127.0.0.1:6379/2")

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": REDIS_CACHE_URL,
        "KEY_PREFIX": f"{PROJECT_SLUG}:cache",
    }
}

CELERY_BROKER_URL = REDIS_BROKER_URL
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True
CELERY_BROKER_TRANSPORT_OPTIONS = {
    "visibility_timeout": 7200,
    "global_keyprefix": f"{PROJECT_SLUG}:celery:",
}
CELERY_TASK_DEFAULT_QUEUE = PROJECT_SLUG
CELERY_TASK_DEFAULT_EXCHANGE = PROJECT_SLUG
CELERY_TASK_DEFAULT_ROUTING_KEY = PROJECT_SLUG
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TASK_IGNORE_RESULT = True
CELERY_TASK_ACKS_LATE = True
CELERY_TASK_REJECT_ON_WORKER_LOST = True
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_WORKER_CANCEL_LONG_RUNNING_TASKS_ON_CONNECTION_LOSS = True
CELERY_TASK_SOFT_TIME_LIMIT = 270
CELERY_TASK_TIME_LIMIT = 300
```

Bila proyek memakai `radian-kit`, seluruh blok di atas + Django system checks + perintah
`manage.py check_redis_celery` sudah dibungkus dalam objek `@local/redis-foundation`.

## 4. Unit systemd & Docker Compose

### systemd Worker & Beat

```ini
# /etc/systemd/system/billing-app-worker.service
ExecStart=/srv/billing-app/backend/.venv/bin/celery -A config.celery_app worker \
  -l info -Q billing-app --concurrency 2 --hostname billing-app-worker@%H
```

```ini
# /etc/systemd/system/billing-app-beat.service (TEPAT 1 INSTANCE)
StateDirectory=billing-app-beat
ExecStart=/srv/billing-app/backend/.venv/bin/celery -A config.celery_app beat \
  -l info -s /var/lib/billing-app-beat/celerybeat-schedule
```

### Docker Compose

```yaml
services:
  redis:
    image: redis:7.4-alpine
    command: ["redis-server", "--appendonly", "yes", "--maxmemory-policy", "noeviction"]
    # JANGAN publish "6379:6379" ke publik (Docker melewati UFW).
    # Jika butuh diakses dari host VPS saja:
    # ports: ["127.0.0.1:6379:6379"]
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 15s
      timeout: 5s
      retries: 5

  worker:
    command:
      - celery
      - -A
      - config.celery_app
      - worker
      - -l
      - info
      - -Q
      - billing-app
      - --concurrency
      - "2"
      - --hostname
      - billing-app-worker@%h
    stop_grace_period: 120s
    healthcheck:
      test: ["CMD-SHELL", "celery -A config.celery_app inspect ping -t 5 -d billing-app-worker@$$HOSTNAME"]
      interval: 30s
      timeout: 10s
      retries: 3
```

## 5. Pemisahan Broker vs Cache (`maxmemory-policy`)

| Peran | Kebijakan `maxmemory-policy` | Alasan |
|---|---|---|
| Broker Celery | `noeviction` | Eviksi LRU dapat menghapus key antrean atau state `unacked` secara diam-diam |
| Django Cache | `allkeys-lru` atau `volatile-lru` | Cache boleh membuang entri lama saat RAM mendekati batas |

Jika hanya tersedia satu instance Redis di VPS kecil, setel `maxmemory-policy noeviction`
secara global, berikan TTL (`TIMEOUT`) pada semua entri cache Django agar tidak memakan RAM
tanpa batas, dan pisahkan nomor DB broker vs cache (`REDIS_BROKER_DB` vs `REDIS_CACHE_DB`).

## 6. Hardening Keamanan Redis

- **Binding jaringan**: di `/etc/redis/redis.conf`, pastikan `bind 127.0.0.1 ::1` dan
  `protected-mode yes`.
- **Autentikasi**: aktifkan `requirepass` atau Redis ACL (Redis 6+: user khusus per
  aplikasi yang dibatasi pola key `~<slug>:*`).
- **Larang rahasia di argumen CLI**: gunakan variabel lingkungan `REDISCLI_AUTH` daripada
  `redis-cli -a <password>` agar kredensial tidak terlihat di `ps aux` atau shell history.
- **Redaksi log**: selalu samarkan password pada URL Redis (`redis://user:***@host:port/db`)
  sebelum menulis ke log atau pesan galat.
