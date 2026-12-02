# Connection Pooling dan Konfigurasi Server

## Daftar Isi

1. Pilih strategi pooling
2. Opsi A: pool bawaan Django (5.1+)
3. Opsi B: PgBouncer
4. Tanpa pooler
5. Timeout
6. `postgresql.conf`

## 1. Pilih Strategi Pooling

| Situasi | Pilihan |
|---|---|
| Satu aplikasi Django, WSGI/ASGI, ingin sederhana | Opsi A: pool bawaan Django |
| Banyak aplikasi/worker/service berbagi satu database | Opsi B: PgBouncer |
| Traffic kecil, sedikit worker | Tanpa pooler, `CONN_MAX_AGE` kecil |

Jangan menumpuk Opsi A dan B pada koneksi yang sama; pilih satu.

## 2. Opsi A: Pool Bawaan Django (5.1+)

Butuh `psycopg[pool]` dan `CONN_MAX_AGE = 0` (Django menolak kombinasi lain).

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": env("DB_NAME"),
        "USER": env("DB_USER"),
        "PASSWORD": env("DB_PASSWORD"),
        "HOST": env("DB_HOST"),
        "PORT": env("DB_PORT", default="5432"),
        "CONN_MAX_AGE": 0,
        "OPTIONS": {
            "pool": {"min_size": 2, "max_size": 10, "timeout": 10},
        },
    }
}
```

Total koneksi ke server = `max_size` x jumlah proses. Hitung agar tidak melewati
`max_connections`.

## 3. Opsi B: PgBouncer (transaction mode)

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": env("DB_NAME"),
        "USER": env("DB_USER"),
        "PASSWORD": env("DB_PASSWORD"),
        "HOST": env("PGBOUNCER_HOST", default="localhost"),
        "PORT": env("PGBOUNCER_PORT", default="6432"),
        "DISABLE_SERVER_SIDE_CURSORS": True,   # wajib di transaction pooling (untuk .iterator())
        "CONN_MAX_AGE": 0,                     # aman; nilai kecil juga boleh, PgBouncer yang menahan koneksi server
        "CONN_HEALTH_CHECKS": True,
    }
}
```

```ini
# pgbouncer.ini
[databases]
mydb = host=localhost port=5432 dbname=mydb

[pgbouncer]
pool_mode = transaction
max_client_conn = 200
default_pool_size = 20
ignore_startup_parameters = extra_float_digits
```

Batasan transaction mode: tidak ada state sesi antar-transaksi. Hindari `SET` tanpa
`LOCAL`, advisory lock tingkat sesi, `LISTEN/NOTIFY`, dan cursor server-side. Prepared
statement psycopg 3 memerlukan PgBouncer 1.21+ (dukungan protokol) atau
`prepare_threshold: None` di `OPTIONS`.

Jangan memasang `statement_timeout` lewat `OPTIONS["options"]` ("-c ..."): PgBouncer
menolak startup parameter `options` kecuali ada di `ignore_startup_parameters`. Set
timeout per role (bagian 5).

## 4. Tanpa Pooler

`CONN_MAX_AGE = 60` mengurangi biaya membuka koneksi tiap request. Cocok untuk WSGI dengan
sedikit worker. Di ASGI atau dengan banyak thread, koneksi persisten bisa menumpuk dan
menghabiskan `max_connections`; pakai Opsi A. Aktifkan `CONN_HEALTH_CHECKS = True`.

## 5. Timeout

Timeout dipasang per role aplikasi, bukan global, agar migrasi, `pg_dump`, dan job
batch dengan role lain tidak ikut terbunuh:

```sql
ALTER ROLE app_user SET statement_timeout = '30s';
ALTER ROLE app_user SET idle_in_transaction_session_timeout = '60s';
ALTER ROLE app_user SET lock_timeout = '10s';
-- Role migrasi: tanpa statement_timeout, tetapi lock_timeout tetap pendek
ALTER ROLE migrator SET lock_timeout = '5s';
```

## 6. `postgresql.conf`

Titik awal untuk VPS 4 GB RAM; sesuaikan dengan spek dan hasil monitoring (alat bantu: PGTune).

```ini
shared_buffers = 1GB                    # ~25% RAM
effective_cache_size = 3GB              # perkiraan cache OS + buffers (50-75% RAM)
work_mem = 16MB                         # PER operasi sort/hash; dikali koneksi dan operasi paralel
maintenance_work_mem = 256MB            # VACUUM, CREATE INDEX
max_connections = 100                   # turunkan bila memakai pooler
random_page_cost = 1.1                  # untuk SSD/NVMe
shared_preload_libraries = 'pg_stat_statements'   # butuh restart
track_io_timing = on
log_min_duration_statement = 500        # ms; catat query lambat
log_lock_waits = on
```

`work_mem` besar dikalikan jumlah koneksi dan node plan bisa menghabiskan RAM. Untuk satu
query berat naikkan per sesi (`SET LOCAL work_mem = '128MB'`) alih-alih global.
