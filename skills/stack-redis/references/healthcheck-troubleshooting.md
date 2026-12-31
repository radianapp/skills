# Redis & Celery: Healthcheck & Playbook Troubleshooting Produksi

## 1. Mengapa `/health` Web Saja Tidak Cukup

Endpoint HTTP `/health` biasanya hanya mengecek proses web dan koneksi PostgreSQL. Pada
insiden nyata, web bisa tetap membalas `200 OK` sementara:

- worker Celery mati atau crash-loop,
- broker Redis gagal dijangkau saat `delay()` (dan error tertangkap `try/except`), atau
- worker aplikasi lain pada Redis bersama sedang mencuri task dari antrean `celery`.

## 2. Checklist Pemeriksaan Health di Server Produksi

Jalankan dari server (systemd bare-metal) secara berurutan **sebelum** me-restart service
agar bukti log tidak hilang:

### a. Status Unit systemd

```bash
systemctl is-active myapp-web myapp-worker myapp-beat redis-server postgresql
systemctl status myapp-web myapp-worker myapp-beat --no-pager
```

### b. Health Broker Redis & Kebijakan Memori

```bash
# Jangan gunakan flag -a <password>; pakai REDISCLI_AUTH dari env bila berpassword
redis-cli -h 127.0.0.1 -p 6379 -n <broker_db> PING
redis-cli -h 127.0.0.1 -p 6379 CONFIG GET maxmemory-policy
redis-cli -h 127.0.0.1 -p 6379 -n <broker_db> INFO memory | grep -E "used_memory_human|maxmemory_human"
```

### c. Ping Worker Nyata & Deteksi Tabrakan Lintas Aplikasi

```bash
cd /srv/myapp/backend
ENV_FILE=/srv/myapp/backend/.env DJANGO_SETTINGS_MODULE=config.settings.production \
  .venv/bin/celery -A config.celery_app inspect ping -t 5
```

**Cara membaca hasil `inspect ping`:**

| Temuan | Arti | Tindakan |
|---|---|---|
| Tepat N node `myapp-worker@<host>: OK pong` | Sehat & terisolasi | Selesai |
| Muncul node dengan prefix aplikasi lain (mis. `otherapp-worker@...`) | **TABRAKAN BROKER**: dua aplikasi berbagi Redis DB & control channel yang sama | Pisahkan nomor DB di `REDIS_URL`, pasang `global_keyprefix`, `-Q <slug>`, restart worker |
| `DuplicateNodenameWarning: Received multiple replies from node name: celery@...` | Ada 2+ worker memakai nama generik sama (sering terjadi saat 2 app sama-sama memakai `celery@%H`) | Cek `ps aux \| grep celery` dan `systemctl list-units '*worker*'`, ubah ke `--hostname <slug>-worker@%H` |
| Timeout / `Error: No nodes replied` | Worker mati, salah `REDIS_URL`, atau tidak terhubung ke broker | Cek `journalctl -u myapp-worker -n 100` |

### d. Cek Panjang Antrean & Task Terdaftar

```bash
# Cek antrean menunggu (sertakan global_keyprefix bila aktif)
redis-cli -n <broker_db> LLEN "<slug>:celery:<slug>"

# Pastikan task yang dikirim benar-benar terdaftar pada worker aplikasi ini
ENV_FILE=/srv/myapp/backend/.env DJANGO_SETTINGS_MODULE=config.settings.production \
  .venv/bin/celery -A config.celery_app inspect active reserved registered
```

### e. Cek Celery Beat

```bash
journalctl -u myapp-beat -n 40 --no-pager
```

Beat sehat jika rutin mencetak baris `Scheduler: Sending due task ...` sesuai interval
`CELERY_BEAT_SCHEDULE`. Bila pada log worker ada jadwal rutin (mis. tiap menit) yang
**bolong acak** (`06:41`, lompat `06:42`, lalu `06:43`), itu gejala kuat ada worker asing
yang ikut mengambil task dari queue yang sama.

## 3. Verifikasi Otomatis Pasca-Deploy

Pada proyek yang memasang `@local/redis-foundation` dari `radian-kit`, tambahkan satu baris
verifikasi di akhir skrip deploy (setelah restart web, worker, dan beat):

```bash
ENV_FILE=/srv/myapp/backend/.env DJANGO_SETTINGS_MODULE=config.settings.production \
  .venv/bin/python manage.py check_redis_celery
```

Perintah tersebut mengembalikan exit code non-nol apabila broker tidak merespons, worker
aplikasi mati, terdapat **worker asing**, atau terdeteksi **nodename ganda**.

## 4. Menangani Job yang Telanjur Macet di Status `queued`

Setelah isolasi Redis diperbaiki dan `inspect ping` bersih (hanya worker aplikasi ini):

1. Cek `LLEN` pada queue. Jika `0`, berarti pesan lama sudah hilang/dibuang worker asing —
   **restart service tidak akan menjalankan job lama tersebut**.
2. Batalkan job macet lewat UI/endpoint pembatalan aplikasi agar tidak menghabiskan kuota
   slot antrean per tenant, lalu picu ulang (unggah/jalankan ulang) dari aplikasi.
3. Jangan biarkan error `delay()` tertelan diam-diam tanpa mengubah status job ke gagal
   atau menyediakan tombol "Coba lagi" di UI.
