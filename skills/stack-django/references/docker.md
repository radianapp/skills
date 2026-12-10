# Django: Deploy dengan Docker / Docker Compose

Panduan satu VPS: Nginx (TLS) di depan gunicorn, dengan worker Celery, beat, PostgreSQL, dan Redis. File di bawah **diuji** (Django 6.1.3): `docker compose config`, hadolint, `nginx -t`, gunicorn di belakang Nginx (redirect HTTPS, static, header CSP/HSTS, Host palsu ditolak 400), dan healthcheck. Build image sendiri belum diuji di lingkungan penyusun skill karena registry diblokir; jalankan `docker compose build` di server atau CI dan baca hasilnya.

> **Aturan eksekusi**: agent menulis file dan menjelaskan perintah. Perintah di server (`docker compose up`, `certbot`, `sudo`) dijalankan oleh user. Jangan pernah membaca, mencetak, atau meng-commit `.env`.

## 1. Layout

```
Dockerfile
compose.yaml
.dockerignore
.env.sample           # WAJIB ada, di-commit (contoh, tanpa nilai rahasia); .env asli TIDAK
deploy/nginx/app.conf
```

## 2. Dockerfile (multi-stage, uv, non-root)

```dockerfile
# syntax=docker/dockerfile:1
# ---- tahap build: pasang dependency dengan uv ----
FROM python:3.13-slim-trixie AS builder
# Pin versi uv; samakan dengan versi uv di mesin developer
COPY --from=ghcr.io/astral-sh/uv:0.13.12 /uv /uvx /bin/
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=0
WORKDIR /app
# Lapisan dependency di-cache selama pyproject.toml/uv.lock tidak berubah
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project --no-dev
COPY . /app
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-dev

# ---- tahap runtime: tanpa uv, tanpa compiler, user non-root ----
FROM python:3.13-slim-trixie
RUN groupadd --system --gid 10001 app \
    && useradd --system --uid 10001 --gid app --home-dir /app --no-create-home app
WORKDIR /app
COPY --from=builder --chown=10001:10001 /app /app
# Folder untuk volume static & jadwal beat; dibuat di image supaya pemiliknya user app
RUN mkdir -p /app/staticfiles /app/run && chown 10001:10001 /app/staticfiles /app/run
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    DJANGO_SETTINGS_MODULE=config.settings.production
USER 10001:10001
EXPOSE 8000
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--access-logfile", "-", "--timeout", "60"]
```

Poin penting:

- Image yang sama dipakai di staging dan production: bangun sekali, ganti environment lewat `DJANGO_SETTINGS_MODULE` di `.env` server (`config.settings.staging` atau `config.settings.production`), bukan dengan membangun image terpisah. Server staging punya `.env`, database, dan bucket sendiri.
- Versi uv di-pin (`0.13.12`); sesuaikan dengan versi yang dipakai tim, jangan `latest`.
- Tahap runtime tidak punya uv maupun compiler; hanya `.venv` hasil build. Image `slim` + `psycopg[binary]` tidak butuh paket apt. Bila memakai `psycopg` tanpa binary, tambahkan `libpq5` di runtime dan `libpq-dev` + compiler di builder.
- User numerik (`10001`) agar `runAsNonRoot` dan volume mudah diaudit.
- Tidak ada `.env` di image; konfigurasi masuk lewat `env_file` saat runtime.
- Pin image dasar ke tag minor (`3.13-slim-trixie`). Untuk build yang bisa diulang persis, pin digest `@sha256:...` dan perbarui lewat Renovate/Dependabot.

`.dockerignore`:

```
.git
.venv
.env
.env.*
!.env.sample
__pycache__/
*.pyc
db.sqlite3
media/
staticfiles/
node_modules/
deploy/certbot-www/
*.dump
```

## 3. compose.yaml

```yaml
# compose.yaml: stack production di satu VPS
# Jalankan: docker compose up -d --build
name: proj

x-app: &app
  image: ${APP_IMAGE:-proj}:${APP_TAG:-latest}
  env_file: .env
  restart: unless-stopped
  logging: &logging
    driver: json-file
    options: { max-size: "10m", max-file: "5" }

services:
  db:
    image: postgres:17-alpine          # Django 6.1 butuh PostgreSQL 15+, Django 6.2 butuh 16+
    restart: unless-stopped
    environment:
      POSTGRES_DB: ${POSTGRES_DB}
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - pg_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U $${POSTGRES_USER} -d $${POSTGRES_DB}"]
      interval: 10s
      timeout: 5s
      retries: 5
    logging: *logging
    # Tidak ada "ports": database hanya bisa diakses dari network compose

  redis:
    image: redis:8-alpine
    restart: unless-stopped
    command: ["redis-server", "--appendonly", "yes"]
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 3s
      retries: 5
    logging: *logging

  # Job sekali jalan setiap deploy: migrate + collectstatic, lalu berhenti
  release:
    <<: *app
    restart: "no"
    command: ["sh", "-c", "python manage.py migrate --noinput && python manage.py collectstatic --noinput"]
    volumes:
      - static_data:/app/staticfiles
    depends_on:
      db: { condition: service_healthy }

  web:
    <<: *app
    build: .                           # satu kali build; service lain memakai image yang sama
    volumes:
      - static_data:/app/staticfiles
    depends_on:
      release: { condition: service_completed_successfully }
      redis: { condition: service_healthy }
    healthcheck:
      test:
        - CMD
        - python
        - -c
        - "import os,urllib.request as u; u.urlopen(u.Request('http://127.0.0.1:8000/health/', headers={'Host': os.environ['APP_DOMAIN'], 'X-Forwarded-Proto': 'https'}), timeout=3)"
      interval: 15s
      timeout: 5s
      retries: 3
      start_period: 20s

  worker:
    <<: *app
    command: ["celery", "-A", "config", "worker", "-l", "INFO", "-Q", "default", "--concurrency", "2", "-n", "worker@%h"]
    stop_grace_period: 120s            # SIGTERM = warm shutdown: task yang berjalan diselesaikan dulu
    healthcheck:
      test: ["CMD-SHELL", "celery -A config inspect ping -t 5 -d worker@$$HOSTNAME"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 30s
    depends_on:
      release: { condition: service_completed_successfully }
      redis: { condition: service_healthy }

  beat:
    <<: *app
    command: ["celery", "-A", "config", "beat", "-l", "INFO", "--schedule", "/app/run/celerybeat-schedule"]
    volumes:
      - beat_data:/app/run
    depends_on:
      release: { condition: service_completed_successfully }
      redis: { condition: service_healthy }

  nginx:
    image: nginx:1.28-alpine
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./deploy/nginx/app.conf:/etc/nginx/conf.d/default.conf:ro
      - static_data:/srv/static:ro
      - /etc/letsencrypt:/etc/letsencrypt:ro
      - ./deploy/certbot-www:/var/www/certbot:ro
    depends_on:
      web: { condition: service_healthy }
    logging: *logging

volumes:
  pg_data:
  redis_data:
  static_data:
  beat_data:
```

Penjelasan keputusan:

| Keputusan | Alasan |
|---|---|
| `release` job terpisah (`migrate` + `collectstatic`), `web`/`worker`/`beat` menunggu `service_completed_successfully` | Migrasi jalan **sekali** per deploy dan gagal-keras sebelum traffic masuk. Jangan taruh `migrate` di command `web` bila ada lebih dari satu replika |
| Satu `build:` (di `web`), service lain memakai tag image yang sama | Satu build, satu artefak. `worker`/`beat` tidak membangun ulang |
| Hanya `nginx` yang punya `ports` | `db`, `redis`, `web` tidak terbuka ke internet |
| `beat` satu instance, jadwal di volume `beat_data` | Dua beat = task terjadwal jalan dobel. Jangan `--scale beat=2` |
| Healthcheck `web` memanggil `/health/` dengan `Host` dan `X-Forwarded-Proto` | `ALLOWED_HOSTS` dan `SECURE_SSL_REDIRECT` menolak request polos ke `127.0.0.1`; tanpa header ini healthcheck gagal terus |
| Worker: `-Q` eksplisit, `stop_grace_period`, healthcheck `inspect ping` | Worker tanpa `-Q` hanya mengonsumsi queue `default`; task yang di-route ke queue lain tidak akan pernah jalan. Tambah service worker per queue (lihat `stack-celery`). `stop_grace_period` memberi waktu warm shutdown sebelum SIGKILL |
| Log `json-file` dengan batas ukuran | Tanpa batas, log Docker memenuhi disk |
| `postgres:17-alpine`, `redis:8-alpine`, `nginx:1.28-alpine` | Django 6.1 butuh PostgreSQL 15+, 6.2 butuh 16+. Pin ke tag minor dan catat saat dinaikkan; **jangan upgrade mayor Postgres dengan mengganti tag** (data lama tidak terbaca; perlu dump/restore atau `pg_upgrade`) |

Bila project butuh object storage sendiri di host yang sama: **jangan memilih MinIO untuk proyek baru** (Community Edition diarsipkan April 2026, tanpa image resmi). Pakai backend S3-kompatibel yang dipelihara (mis. Garage dengan tag versi, bukan `latest`), tanpa `ports` publik; publikasi lewat Nginx bila perlu domain, dan konsol/admin hanya lewat SSH tunnel. Instalasi MinIO yang sudah ada di-pin per digest dan dijadwalkan migrasi. Lihat skill `stack-object-storage`.

## 4. Nginx (`deploy/nginx/app.conf`)

```nginx
# Rate limit untuk API: DRF tidak membatasi percobaan token salah (401 dijawab sebelum throttle)
limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
limit_req_status 429;

upstream django {
    server web:8000;
}

server {
    listen 80;
    server_name example.com;

    location /.well-known/acme-challenge/ { root /var/www/certbot; }
    location / { return 301 https://$host$request_uri; }
}

server {
    listen 443 ssl;
    http2 on;
    server_name example.com;

    ssl_certificate     /etc/letsencrypt/live/example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/example.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;

    client_max_body_size 20m;
    server_tokens off;

    location /static/ {
        alias /srv/static/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    location /api/ {
        limit_req zone=api burst=20 nodelay;
        proxy_pass http://django;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Request-ID $request_id;
        proxy_read_timeout 60s;
    }

    location / {
        proxy_pass http://django;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 60s;
    }
}
```

- Ganti `example.com` di tiga tempat. Nginx 1.25.1+ memakai `http2 on;`; di versi lebih lama tulis `listen 443 ssl http2;`.
- Nginx **menimpa** `X-Forwarded-Proto` dengan `$scheme`. Itu satu-satunya alasan `SECURE_PROXY_SSL_HEADER` aman dipasang di `production.py`. Jangan pasang bila request bisa mencapai gunicorn tanpa lewat Nginx.
- `/api/` dibatasi 10 request/detik per IP (burst 20) dan meneruskan `X-Request-ID` ke Django untuk tracing. Ini satu-satunya pembatas untuk percobaan token salah; lihat skill `stack-drf`.
- Static dilayani Nginx dari volume `static_data` (diisi job `release`). Media di S3/MinIO, bukan di container.

## 5. Variabel environment (`.env.sample`)

Semua konfigurasi environment ada di `.env` (tidak di-commit); `.env.sample` adalah contoh yang **wajib ada** dan di-commit. Setiap variabel yang dibaca kode harus tercantum di `.env.sample` (aturan lengkap di `settings.md`, bagian "File .env dan .env.sample").

```
# Salin ke .env lalu isi. Jangan commit .env.
APP_DOMAIN=example.com
SECRET_KEY=ganti-dengan-nilai-acak-panjang
ALLOWED_HOSTS=example.com
CSRF_TRUSTED_ORIGINS=https://example.com
POSTGRES_DB=app
POSTGRES_USER=app
POSTGRES_PASSWORD=ganti-password-kuat
DATABASE_URL=postgres://app:ganti-password-kuat@db:5432/app
REDIS_URL=redis://redis:6379/0
WEB_CONCURRENCY=3
```

Buat `.env` di server dengan `cp .env.sample .env`, isi nilai rahasia sendiri (`python -c "import secrets; print(secrets.token_urlsafe(50))"` untuk `SECRET_KEY`), lalu `chmod 600 .env`. `DATABASE_URL` harus memakai password yang sama dengan `POSTGRES_PASSWORD`. Karakter khusus di password (`@`, `/`, `:`) harus di-URL-encode di `DATABASE_URL`.

## 6. Alur Deploy Pertama (dijalankan user)

1. DNS `example.com` mengarah ke VPS; port 80 dan 443 terbuka di firewall/security group.
2. Terbitkan sertifikat **sebelum** Nginx dijalankan (blok `443` butuh file sertifikat, jadi Nginx tidak bisa start tanpanya): jalankan `certbot certonly --standalone -d example.com` sebagai root di host (port 80 harus kosong). Untuk perpanjangan otomatis saat Nginx sudah memakai port 80, pakai `certbot renew --authenticator webroot --webroot-path <path>/deploy/certbot-www` dengan deploy hook `docker compose -f <path>/compose.yaml exec nginx nginx -s reload`. Uji dengan `certbot renew --dry-run`.
3. `docker compose build`
4. `docker compose up -d`
5. `docker compose ps` (semua `healthy`/`running`, `release` berstatus `exited (0)`), lalu `curl -I https://example.com/health/`.
6. Buat superuser: `docker compose run --rm web python manage.py createsuperuser`.

> **Docker melewati UFW.** Port yang dipublikasikan Docker (`ports:`) dipasang langsung di iptables dan tidak tersaring aturan UFW. Karena itu hanya `nginx` yang boleh punya `ports`. Jangan publikasikan `5432` atau `6379` walau UFW "menutupnya".

## 7. Deploy Versi Baru

```bash
git pull
docker compose build
docker compose up -d          # release jalan lagi (migrate + collectstatic), lalu web/worker/beat diganti
docker compose ps
docker compose logs --tail=100 web worker
```

Migrasi harus **backward-compatible** satu versi (tambah kolom nullable dulu, hapus kolom di rilis berikutnya) supaya rollback image tidak merusak data. Untuk rollback: tag image per rilis (`APP_TAG=v1.4.0` di `.env`), kembalikan tag lama, `docker compose up -d`. Migrasi yang sudah jalan tidak otomatis mundur; mundurkan manual dengan `migrate <app> <nomor>` hanya bila migrasinya reversible dan sudah direview.

## 8. Operasional

| Kebutuhan | Perintah |
|---|---|
| Log | `docker compose logs -f --tail=100 web` |
| Shell Django | `docker compose exec web python manage.py shell` |
| Backup database | `docker compose exec -T db pg_dump -U "$POSTGRES_USER" -Fc "$POSTGRES_DB" > backup_$(date +%F).dump` |
| Restore (ke DB kosong) | `docker compose exec -T db pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists < backup.dump` |
| Pangkas image lama | `docker image prune -f` |
| Cek pemakaian disk | `docker system df` |

Simpan backup di luar VPS dan **uji restore** minimal sekali per kuartal. Volume `pg_data` bukan backup.

## 9. Development Lokal

Untuk development, jalankan hanya dependensi di container dan Django di host:

```yaml
# compose.dev.yaml
services:
  db:
    image: postgres:17-alpine
    environment: { POSTGRES_DB: app, POSTGRES_USER: app, POSTGRES_PASSWORD: dev-only }
    ports: ["127.0.0.1:5432:5432"]     # hanya loopback
  redis:
    image: redis:8-alpine
    ports: ["127.0.0.1:6379:6379"]
```

`docker compose -f compose.dev.yaml up -d`, lalu `uv run python manage.py runserver` dengan `DATABASE_URL=postgres://app:dev-only@localhost:5432/app`. Password `dev-only` hanya boleh ada di file dev, tidak pernah dipakai di server.

## 10. Checklist

- [ ] `uv.lock` di-commit; build memakai `uv sync --locked`
- [ ] Versi uv, Python, Postgres, Redis, Nginx di-pin (tidak ada `latest`)
- [ ] `.dockerignore` mengecualikan `.env`, `.git`, `.venv`, `media/`, dump
- [ ] Container berjalan sebagai user non-root
- [ ] Hanya `nginx` yang mempublikasikan port (80, 443)
- [ ] `migrate` jalan sekali lewat job `release`, bukan di command `web`
- [ ] Beat satu instance
- [ ] Healthcheck `web`, `db`, `redis` ada; `depends_on` memakai `condition`
- [ ] Log dibatasi ukurannya
- [ ] `.env` `chmod 600`, tidak di-commit, tidak ada di image
- [ ] Backup `pg_dump` terjadwal di luar VPS dan restore sudah diuji
- [ ] Sertifikat TLS memperbarui diri dan Nginx di-reload setelahnya
- [ ] `check --deploy` bersih

## 11. Risiko

| Risiko | Dampak | Mitigasi |
|---|---|---|
| Port DB/Redis terpublikasi, UFW dikira melindungi | Database terbuka ke internet | Tanpa `ports` selain nginx |
| `migrate` bersamaan dari banyak replika | Migrasi ganda/konflik | Job `release` tunggal |
| Tag `latest` | Build tidak bisa diulang, kejutan saat pull | Pin versi, perbarui terencana |
| Ganti tag Postgres mayor | Container gagal start, data tidak terbaca | `pg_dump`/`pg_restore` atau `pg_upgrade` |
| `.env` ikut ter-copy ke image | Secret bocor lewat registry | `.dockerignore`, scan image |
| Log tak terbatas | Disk penuh, server mati | `logging.options.max-size` |
| Backup tidak pernah diuji | Gagal pulih saat insiden | Uji restore berkala |

Hardening server (SSH, firewall, fail2ban, unattended-upgrades) ada di skill `ops-deploy-vps`.
