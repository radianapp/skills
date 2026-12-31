# Deploy ke VPS: Server Initial Setup

## 2. Server Initial Setup

Contoh untuk **Ubuntu 24.04 LTS** (Python 3.12 bawaan). Di versi lain, nama paket Python
bisa berbeda; uv juga bisa mengunduh Python sendiri (`uv python install 3.12`).

```bash
# Update sistem
sudo apt update && sudo apt upgrade -y

# Install dependencies dasar
sudo apt install -y python3.12 python3.12-venv build-essential \
    libpq-dev nginx postgresql postgresql-contrib redis-server \
    certbot python3-certbot-nginx git curl ufw

# Install uv system-wide agar user aplikasi juga bisa memakainya.
# Unduh installer, tinjau, baru jalankan (jangan di-pipe langsung ke shell).
curl -LsSf https://astral.sh/uv/install.sh -o /tmp/uv-install.sh
less /tmp/uv-install.sh
sudo env UV_INSTALL_DIR=/usr/local/bin UV_NO_MODIFY_PATH=1 sh /tmp/uv-install.sh
uv --version

# Firewall dasar
sudo ufw allow OpenSSH
sudo ufw allow 'Nginx Full'
sudo ufw enable

# Buat user khusus untuk aplikasi (jangan run sebagai root).
# User sistem tidak punya shell login (/usr/sbin/nologin) dan home-nya 0750.
sudo adduser --system --group --home /home/appuser appuser

# Update keamanan otomatis
sudo apt install -y unattended-upgrades fail2ban
sudo dpkg-reconfigure -plow unattended-upgrades
```

### 2a. Hardening SSH

Lakukan dari sesi yang sudah login dengan **user admin non-root + SSH key** yang sudah
diuji. Jangan menutup sesi saat ini sampai login baru berhasil.

```bash
# Di laptop: salin public key ke user admin di server
ssh-copy-id admin@SERVER_IP

# Di server: matikan login root dan password
sudo tee /etc/ssh/sshd_config.d/99-hardening.conf >/dev/null <<'EOF'
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication no
PubkeyAuthentication yes
EOF
sudo sshd -t                 # validasi sintaks; jangan lanjut bila error
sudo systemctl reload ssh    # Ubuntu 24.04: nama service "ssh"

# Uji dari terminal BARU di laptop sebelum menutup sesi lama:
ssh admin@SERVER_IP
```

`fail2ban` dengan konfigurasi bawaan sudah melindungi `sshd` dari tebakan kata sandi berulang.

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
        └── logs/
            ├── gunicorn.log
            └── celery.log

/var/www/myapp/
├── static/                          # STATIC_ROOT (collectstatic), dibaca Nginx
└── media/                           # MEDIA_ROOT (jika tidak pakai MinIO)
```

Home user sistem di Ubuntu 24.04 ber-mode `0750`, sehingga Nginx (`www-data`) tidak bisa
membaca file di dalamnya. Letakkan static dan media di `/var/www/myapp/`:

```bash
sudo mkdir -p /var/www/myapp/static /var/www/myapp/media
sudo chown -R appuser:www-data /var/www/myapp
sudo chmod -R 2750 /var/www/myapp          # grup www-data bisa membaca; file baru ikut grup
# settings production: STATIC_ROOT=/var/www/myapp/static, MEDIA_ROOT=/var/www/myapp/media
```

## 4. Deploy Aplikasi

```bash
# Sebagai user appuser (akun sistem tanpa shell login, jadi bukan "su -")
sudo -u appuser -H bash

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
    --bind unix:/run/myapp-gunicorn/gunicorn.sock \
    --access-logfile /home/appuser/apps/myapp/logs/gunicorn-access.log \
    --error-logfile /home/appuser/apps/myapp/logs/gunicorn-error.log \
    --timeout 60
ExecReload=/bin/kill -s HUP $MAINPID
KillMode=mixed
TimeoutStopSec=5
PrivateTmp=true
# Setiap service punya RuntimeDirectory sendiri: systemd menghapus folder ini saat service
# berhenti, jadi folder bersama akan ikut menghapus socket/pid service lain.
RuntimeDirectory=myapp-gunicorn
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
# "celery worker" berjalan di foreground (tidak fork), jadi Type=simple.
# Type=forking hanya untuk "celery multi start".
Type=simple
User=appuser
Group=appuser
WorkingDirectory=/home/appuser/apps/myapp/repo
EnvironmentFile=/home/appuser/apps/myapp/.env
ExecStart=/home/appuser/apps/myapp/repo/.venv/bin/celery -A config worker \
    --loglevel=INFO \
    --logfile=/home/appuser/apps/myapp/logs/celery-worker.log \
    -Q myapp,myapp-high \
    --hostname myapp-worker@%H
Restart=on-failure
RestartSec=5
# Beri waktu task yang sedang jalan untuk selesai (warm shutdown) saat stop/restart
TimeoutStopSec=300

[Install]
WantedBy=multi-user.target
```

> **Multi-app di satu VPS:** Jangan pernah memakai queue bawaan `celery`/`default` atau
> `--hostname celery@%H` pada Redis bersama; lihat `stack-redis` untuk isolasi 4 lapis dan
> verifikasi `celery -A config inspect ping` (nol worker asing & nol `DuplicateNodenameWarning`).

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
StateDirectory=myapp-beat
ExecStart=/home/appuser/apps/myapp/repo/.venv/bin/celery -A config beat \
    --loglevel=INFO \
    --schedule=/var/lib/myapp-beat/celerybeat-schedule \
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
    server unix:/run/myapp-gunicorn/gunicorn.sock fail_timeout=0;
}

server {
    listen 80;
    server_name app.example.com;

    client_max_body_size 20M;

    location /static/ {
        alias /var/www/myapp/static/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    location /media/ {
        alias /var/www/myapp/media/;
    }

    location / {
        proxy_pass http://myapp_gunicorn;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
    }

    # Blok semua dotfile (.env, .git, dll.) kecuali .well-known untuk validasi sertifikat
    location ~ /\.(?!well-known) {
        deny all;
        return 404;
    }
}
```

Setelah Certbot memasang sertifikat (ia menambahkan blok `listen 443 ssl` dan redirect HTTP
ke HTTPS), tambahkan header keamanan di blok HTTPS. HSTS baru dipasang setelah HTTPS
dipastikan berjalan, karena browser akan mengingatnya:

```nginx
add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
add_header X-Content-Type-Options "nosniff" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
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

Di setiap VPS aplikasi, Gunicorn bind ke **IP privat** (mis. `--bind 10.0.1.1:8000`), bukan
`0.0.0.0`, dan firewall hanya mengizinkan port itu dari IP load balancer:
`sudo ufw allow from 10.0.1.10 to any port 8000 proto tcp`.

> **Catatan penting:** Untuk load balancing multi-VPS, `SECRET_KEY`, session storage (gunakan Redis, bukan database session lokal), dan media files (gunakan MinIO, bukan disk lokal) **harus shared** antar VPS — jika tidak, user akan logout acak atau file tidak konsisten.

