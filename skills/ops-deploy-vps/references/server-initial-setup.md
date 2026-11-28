# Deploy ke VPS: Server Initial Setup

## 2. Server Initial Setup

```bash
# Update sistem
sudo apt update && sudo apt upgrade -y

# Install dependencies dasar
sudo apt install -y python3.12 python3.12-venv build-essential \
    libpq-dev nginx postgresql postgresql-contrib redis-server \
    certbot python3-certbot-nginx git curl ufw

# Install uv (package manager): unduh installer, tinjau, baru jalankan (jangan di-pipe langsung ke shell)
curl -LsSf https://astral.sh/uv/install.sh -o /tmp/uv-install.sh
less /tmp/uv-install.sh
sh /tmp/uv-install.sh
source $HOME/.local/bin/env

# Firewall dasar
sudo ufw allow OpenSSH
sudo ufw allow 'Nginx Full'
sudo ufw enable

# Buat user khusus untuk aplikasi (jangan run sebagai root)
sudo adduser --system --group --home /home/appuser appuser
```

## 3. Struktur Direktori Production

```
/home/appuser/
└── apps/
    └── myapp/
        ├── repo/                    # Git clone project
        │   ├── .venv/               # uv virtual environment
        │   ├── config/
        │   ├── apps/
        │   ├── manage.py
        │   └── pyproject.toml
        ├── .env                     # Environment variables (PERMISSION 600)
        ├── logs/
        │   ├── gunicorn.log
        │   └── celery.log
        └── media/                   # User uploads (jika tidak pakai MinIO)
```

## 4. Deploy Aplikasi

```bash
# Sebagai user appuser
sudo su - appuser

cd ~/apps
git clone https://github.com/ORG/myapp.git myapp/repo
cd myapp/repo

# Setup environment
cp .env.example ../.env
chmod 600 ../.env

# Install dependencies
uv sync --no-dev

# Migrate & collect static
uv run python manage.py migrate
uv run python manage.py collectstatic --noinput

# Buat superuser (sekali saja)
uv run python manage.py createsuperuser
```

## 5. Gunicorn — systemd Service

```ini
# /etc/systemd/system/myapp-gunicorn.service
[Unit]
Description=Gunicorn daemon for MyApp
After=network.target postgresql.service redis-server.service

[Service]
Type=notify
User=appuser
Group=appuser
WorkingDirectory=/home/appuser/apps/myapp/repo
EnvironmentFile=/home/appuser/apps/myapp/.env
ExecStart=/home/appuser/apps/myapp/repo/.venv/bin/gunicorn \
    config.wsgi:application \
    --workers 4 \
    --bind unix:/run/myapp/gunicorn.sock \
    --access-logfile /home/appuser/apps/myapp/logs/gunicorn-access.log \
    --error-logfile /home/appuser/apps/myapp/logs/gunicorn-error.log \
    --timeout 60
ExecReload=/bin/kill -s HUP $MAINPID
KillMode=mixed
TimeoutStopSec=5
PrivateTmp=true
RuntimeDirectory=myapp
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
# Aktivasi
sudo systemctl daemon-reload
sudo systemctl enable myapp-gunicorn
sudo systemctl start myapp-gunicorn
sudo systemctl status myapp-gunicorn

# Lihat log
sudo journalctl -u myapp-gunicorn -f
```

## 6. Celery Worker & Beat — systemd Service

```ini
# /etc/systemd/system/myapp-celery-worker.service
[Unit]
Description=Celery Worker for MyApp
After=network.target redis-server.service

[Service]
Type=forking
User=appuser
Group=appuser
WorkingDirectory=/home/appuser/apps/myapp/repo
EnvironmentFile=/home/appuser/apps/myapp/.env
ExecStart=/home/appuser/apps/myapp/repo/.venv/bin/celery -A config worker \
    --loglevel=INFO \
    --logfile=/home/appuser/apps/myapp/logs/celery-worker.log \
    --pidfile=/run/myapp/celery-worker.pid \
    -Q default,high_priority
Restart=on-failure
RestartSec=5
RuntimeDirectory=myapp

[Install]
WantedBy=multi-user.target
```

```ini
# /etc/systemd/system/myapp-celery-beat.service
[Unit]
Description=Celery Beat for MyApp
After=network.target redis-server.service

[Service]
Type=simple
User=appuser
Group=appuser
WorkingDirectory=/home/appuser/apps/myapp/repo
EnvironmentFile=/home/appuser/apps/myapp/.env
ExecStart=/home/appuser/apps/myapp/repo/.venv/bin/celery -A config beat \
    --loglevel=INFO \
    --scheduler django_celery_beat.schedulers:DatabaseScheduler \
    --logfile=/home/appuser/apps/myapp/logs/celery-beat.log
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable myapp-celery-worker myapp-celery-beat
sudo systemctl start myapp-celery-worker myapp-celery-beat
```

## 7. Nginx Reverse Proxy

```nginx
# /etc/nginx/sites-available/myapp
upstream myapp_gunicorn {
    server unix:/run/myapp/gunicorn.sock fail_timeout=0;
}

server {
    listen 80;
    server_name app.example.com;

    client_max_body_size 20M;

    location /static/ {
        alias /home/appuser/apps/myapp/repo/staticfiles/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    location /media/ {
        alias /home/appuser/apps/myapp/media/;
    }

    location / {
        proxy_pass http://myapp_gunicorn;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
    }

    # Block akses langsung ke file sensitif
    location ~ /\.(env|git) {
        deny all;
        return 404;
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/myapp /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx

# SSL via Certbot
sudo certbot --nginx -d app.example.com
# Auto-renewal sudah otomatis via systemd timer certbot.timer
sudo systemctl status certbot.timer
```

## 8. Load Balancing Multi-VPS

```nginx
# Nginx sebagai load balancer di depan 2 VPS
upstream app_backend {
    least_conn;  # distribusi berdasarkan koneksi aktif, bukan round-robin murni
    server 10.0.1.1:8000 max_fails=3 fail_timeout=30s;  # VPS 1
    server 10.0.1.2:8000 max_fails=3 fail_timeout=30s;  # VPS 2
}

server {
    listen 80;
    server_name app.example.com;

    location / {
        proxy_pass http://app_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_next_upstream error timeout http_502 http_503;
    }
}
```

> **Catatan penting:** Untuk load balancing multi-VPS, `SECRET_KEY`, session storage (gunakan Redis, bukan database session lokal), dan media files (gunakan MinIO, bukan disk lokal) **harus shared** antar VPS — jika tidak, user akan logout acak atau file tidak konsisten.

