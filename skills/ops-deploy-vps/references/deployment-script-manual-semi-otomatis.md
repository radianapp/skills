# Deploy ke VPS: Deployment Script (Manual/Semi-Otomatis)

## 9. Deployment Script (Manual/Semi-Otomatis)

```bash
#!/bin/bash
# scripts/deploy.sh
set -euo pipefail

APP_DIR="/home/appuser/apps/myapp/repo"
cd "$APP_DIR"

echo "→ Pull latest code..."
git pull origin main

echo "→ Install dependencies..."
uv sync --no-dev

echo "→ Run migrations..."
uv run python manage.py migrate --noinput

echo "→ Collect static files..."
uv run python manage.py collectstatic --noinput

echo "→ Restart services..."
sudo systemctl restart myapp-gunicorn
sudo systemctl restart myapp-celery-worker
sudo systemctl restart myapp-celery-beat

echo "→ Health check..."
sleep 3
curl -f http://localhost/health/ || (echo "❌ Health check gagal!" && exit 1)

echo "✅ Deploy selesai."
```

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

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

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
    command: >
      sh -c "uv run python manage.py migrate --noinput &&
             uv run python manage.py collectstatic --noinput &&
             gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 4"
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

