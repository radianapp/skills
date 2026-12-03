# Deploy ke VPS: Deployment Script (Manual/Semi-Otomatis)

## 9. Deployment Script (Manual/Semi-Otomatis)

Deploy versi yang jelas (tag atau commit), simpan versi sebelumnya untuk rollback, dan
backup database sebelum migrasi. Script dijalankan sebagai `appuser`.

```bash
#!/bin/bash
# scripts/deploy.sh <tag-atau-commit>   mis. ./scripts/deploy.sh v1.3.0
set -euo pipefail

REF="${1:?Pakai: deploy.sh <tag-atau-commit>}"
APP_DIR="/home/appuser/apps/myapp/repo"
STATE_DIR="/home/appuser/apps/myapp"
BACKUP_DIR="/home/appuser/backups"
cd "$APP_DIR"

PREV=$(git rev-parse HEAD)
echo "$PREV" > "$STATE_DIR/previous_release"
echo "→ Versi sekarang: $PREV, target: $REF"

echo "→ Ambil kode..."
git fetch --tags origin
git checkout --detach "$REF"

echo "→ Install dependency (sesuai lockfile)..."
uv sync --no-dev --frozen

echo "→ Backup database sebelum migrasi..."
mkdir -p "$BACKUP_DIR"
set -a; . "$STATE_DIR/.env"; set +a
pg_dump -Fc "$DATABASE_URL" -f "$BACKUP_DIR/pre-$(date +%Y%m%d-%H%M%S).dump"

echo "→ Migrasi dan static..."
uv run python manage.py migrate --noinput
uv run python manage.py collectstatic --noinput

echo "→ Restart service..."
sudo /usr/bin/systemctl restart myapp-gunicorn myapp-celery-worker myapp-celery-beat

echo "→ Health check..."
sleep 3
if ! curl -fsS -H "Host: app.example.com" http://127.0.0.1/health/ >/dev/null; then
  echo "Health check gagal. Rollback kode: ./scripts/rollback.sh" >&2
  exit 1
fi
echo "Deploy $REF selesai. Versi sebelumnya: $PREV"
```

```bash
#!/bin/bash
# scripts/rollback.sh   kembali ke versi sebelum deploy terakhir (kode saja)
set -euo pipefail
APP_DIR="/home/appuser/apps/myapp/repo"
PREV=$(cat /home/appuser/apps/myapp/previous_release)
cd "$APP_DIR"
git checkout --detach "$PREV"
uv sync --no-dev --frozen
uv run python manage.py collectstatic --noinput
sudo /usr/bin/systemctl restart myapp-gunicorn myapp-celery-worker myapp-celery-beat
echo "Rollback ke $PREV selesai."
```

`appuser` tidak punya sudo penuh. Izinkan hanya perintah restart yang dibutuhkan, dan selalu
validasi file sudoers sebelum dipakai (file rusak bisa mengunci akses sudo):

```bash
sudo tee /etc/sudoers.d/myapp-deploy >/dev/null <<'EOF'
appuser ALL=(root) NOPASSWD: /usr/bin/systemctl restart myapp-gunicorn myapp-celery-worker myapp-celery-beat
EOF
sudo chmod 440 /etc/sudoers.d/myapp-deploy
sudo visudo -cf /etc/sudoers.d/myapp-deploy
```

**Migrasi dan rollback.** Rollback kode tidak membatalkan migrasi. Buat migrasi yang
kompatibel ke belakang (pola expand → migrate → contract: tambah kolom dulu, hapus kolom lama
di rilis berikutnya), sehingga kode versi lama tetap jalan di skema baru. Bila migrasi merusak
data, pulihkan dari backup `pre-*.dump` dengan `pg_restore` (lihat skill `stack-postgresql`).

## 11. Struktur Project

```
project_root/
├── Dockerfile
├── docker-compose.yml
├── docker-compose.prod.yml
├── .dockerignore
├── .env
├── config/
├── apps/
└── manage.py
```

## 12. Dockerfile — Multi-Stage Build

```dockerfile
# Dockerfile
FROM python:3.12-slim AS builder

# Install uv: patok ke versi tertentu (lihat rilis uv), bukan :latest, agar build bisa diulang
COPY --from=ghcr.io/astral-sh/uv:<versi> /uv /uvx /bin/

WORKDIR /app

# Install dependencies dulu (cache layer terpisah dari source code)
COPY pyproject.toml uv.lock ./
RUN uv sync --no-dev --frozen --no-install-project

# Copy source code
COPY . .
RUN uv sync --no-dev --frozen

# ─────────────────────────────────────────
FROM python:3.12-slim AS runtime

RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

# User non-root
RUN groupadd -r django && useradd -r -g django django

WORKDIR /app
COPY --from=builder --chown=django:django /app /app

ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

USER django

EXPOSE 8000

CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "4"]
```

```dockerfile
# .dockerignore
.venv/
__pycache__/
*.pyc
.git/
.env
*.sqlite3
media/
staticfiles/
.pytest_cache/
node_modules/
```

## 13. docker-compose.yml — Development

```yaml
# docker-compose.yml
services:
  web:
    build: .
    command: >
      sh -c "uv run python manage.py migrate &&
             uv run python manage.py runserver 0.0.0.0:8000"
    volumes:
      - .:/app
    ports:
      - "8000:8000"
    env_file: .env
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_started

  celery_worker:
    build: .
    command: uv run celery -A config worker -l INFO -Q default,high_priority
    volumes:
      - .:/app
    env_file: .env
    depends_on:
      - db
      - redis

  celery_beat:
    build: .
    command: >
      uv run celery -A config beat -l INFO
      --scheduler django_celery_beat.schedulers:DatabaseScheduler
    volumes:
      - .:/app
    env_file: .env
    depends_on:
      - db
      - redis

  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: ${DB_NAME}
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${DB_USER}"]
      interval: 5s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data

  minio:
    image: minio/minio:latest
    command: server /data --console-address ":9001"
    environment:
      MINIO_ROOT_USER: ${MINIO_ACCESS_KEY}
      MINIO_ROOT_PASSWORD: ${MINIO_SECRET_KEY}
    ports:
      - "9000:9000"
      - "9001:9001"
    volumes:
      - minio_data:/data

volumes:
  postgres_data:
  redis_data:
  minio_data:
```

## 14. docker-compose.prod.yml — Production Override

```yaml
# docker-compose.prod.yml — jalankan dengan: docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
services:
  web:
    build:
      context: .
      target: runtime
    # Image runtime tidak berisi uv; virtualenv sudah ada di PATH. Migrasi dijalankan sebagai
    # job sekali jalan sebelum deploy, bukan di command web (bisa balapan bila web > 1 replika):
    #   docker compose -f docker-compose.yml -f docker-compose.prod.yml run --rm web python manage.py migrate
    command: >
      sh -c "python manage.py collectstatic --noinput &&
             gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 4"
    ports: !reset []   # jangan publikasikan 8000 ke internet; akses lewat Nginx (Compose >= 2.24)
    volumes: []  # tidak mount source code di production — pakai image yang sudah di-build
    restart: unless-stopped
    deploy:
      resources:
        limits:
          memory: 512M

  celery_worker:
    restart: unless-stopped
    volumes: []
    deploy:
      resources:
        limits:
          memory: 512M

  celery_beat:
    restart: unless-stopped
    volumes: []

  minio:
    ports: !reset []   # konsol dan API MinIO tidak dibuka ke publik

  db:
    restart: unless-stopped
    # Production: pertimbangkan managed PostgreSQL terpisah, bukan container
    # untuk kemudahan backup dan high availability

  redis:
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/conf.d/default.conf:ro
      - static_volume:/app/staticfiles:ro
      - ./certbot/conf:/etc/letsencrypt:ro
    ports:
      - "80:80"
      - "443:443"
    restart: unless-stopped
    depends_on:
      - web

volumes:
  static_volume:
```

> **Docker melewati UFW.** Port yang dipublikasikan (`ports:`) dibuka Docker langsung lewat
> iptables, sehingga aturan `ufw` tidak berlaku untuknya. Di production, publikasikan hanya
> 80/443 milik Nginx; layanan lain cukup di jaringan internal Compose, atau bind ke
> `127.0.0.1:PORT:PORT` bila perlu diakses dari host.

