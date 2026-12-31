---
name: ops-deploy-vps
description: >-
  Panduan deploy aplikasi Django ke VPS: memilih jalur (bare-metal + systemd, container Compose, Dokploy/Coolify, Kubernetes ringan), setup server yang aman, Gunicorn, Celery worker dan beat, Nginx dengan SSL, load balancing multi-VPS, script deploy, checklist keamanan, dan rollback. Pakai saat menyiapkan server baru, deploy atau redeploy, menulis unit systemd atau konfigurasi Nginx, deploy via Dokploy/Coolify, atau memilih strategi deployment. Perintah ber-hak admin selalu dikonfirmasi ke user sebelum dijalankan.
metadata:
  version: "2.4.0"
  status: active
  domain: ops
  type: process
  phase: release
  roles: "devops, developer"
  tags: "deploy, vps, systemd, nginx, gunicorn, ssl, docker, dokploy, coolify, kubernetes"
  inputs: "aplikasi siap rilis, akses server, domain"
  outputs: "server terkonfigurasi, service berjalan, langkah rollback"
  security-reviewed: "SEC-PRIVILEGE"
  dependencies: "Akses SSH ke server, domain, aplikasi Django siap rilis; konfirmasi user untuk perintah sudo"
  limitations: "Fokus VPS + systemd/Compose/Dokploy/Coolify; Kubernetes hanya ringkas; tidak mengelola DNS/cloud provider"
  example: "Siapkan deploy aplikasi Django ke VPS Ubuntu baru dengan Nginx dan SSL"
  last-reviewed: "2026-12-27"
---
# Deploy ke VPS

---

## Keamanan Eksekusi

Skill ini berisi perintah ber-hak admin (`sudo`, systemd, firewall, Nginx). Karena itu:

- Tampilkan perintah yang akan dijalankan dan minta konfirmasi user sebelum menjalankan
  perintah `sudo`, mengubah firewall, atau me-restart service produksi.
- Jangan pernah mengalirkan (pipe) installer dari internet langsung ke shell; unduh, tinjau, lalu jalankan.
- Jangan menampilkan atau menyalin isi `.env`, kunci SSL, atau kredensial ke percakapan.
- Uji di staging lebih dulu bila tersedia; siapkan langkah rollback sebelum deploy.
- Agent menulis konfigurasi dan script; perintah di server dijalankan user. Sebelum
  menyerahkan, validasi yang bisa divalidasi tanpa server dan sebut yang belum diuji:

| Konfigurasi | Validasi |
|---|---|
| Unit systemd | `systemd-analyze verify <file>.service` |
| Nginx | `sudo nginx -t` sebelum `reload` |
| SSH | `sudo sshd -t` sebelum `reload ssh`; uji login di sesi baru sebelum menutup sesi lama |
| sudoers | `sudo visudo -cf /etc/sudoers.d/<file>` |
| Script shell | `bash -n` dan `shellcheck` |

> **Cara memakai**: prinsip dan checklist di file ini selalu berlaku. Detail per topik ada di `references/` (lihat tabel Panduan Detail); baca hanya bagian yang sedang dikerjakan. Konvensi proyek (`AGENTS.md`, `CLAUDE.md`, ADR) menang jika berbeda dengan skill ini.

## 1. Tiga Jalur Deployment — Kapan Pakai Yang Mana

| Jalur | Kapan Dipakai | Kompleksitas | Rekomendasi |
|---|---|---|---|
| **Bare-metal + systemd** | VPS tunggal, tim kecil, butuh kontrol penuh & resource minim | Rendah | ✅ Jalur utama untuk VPS tunggal |
| **Docker Compose** *(atau PaaS: Dokploy / Coolify)* | Butuh konsistensi dev↔prod, multi-service kompleks, mudah pindah VPS, atau butuh UI/Git deploy otomatis | Sedang | 🔜 Direkomendasikan untuk produk baru |
| **Kubernetes** | Multi-server, auto-scaling, traffic sangat tinggi, tim DevOps dedicated | Tinggi | 📌 Referensi masa depan, belum diprioritaskan |

> **Prinsip:** Jangan loncat ke Kubernetes hanya karena terdengar canggih. Kompleksitas operasional K8s tidak sepadan kecuali benar-benar butuh auto-scaling multi-node. Untuk aplikasi tunggal dengan tim kecil, bare-metal/systemd atau Docker Compose (termasuk Dokploy/Coolify) sudah lebih dari cukup.

## Konvensi Default & Opsi Server

Sesuaikan pilihan berikut sebelum setup (detail konfigurasi ada di `references/server-initial-setup.md` dan `references/deployment-script-manual-semi-otomatis.md`):

| Aspek | Opsi Praktis (Solo / Multi-App di 1 VPS) | Opsi Hardened / Terisolasi |
|---|---|---|
| **Direktori app** | `/srv/<myapp>/` (standar FHS untuk data layanan; mudah dibaca Nginx via grup `www-data`) | `/home/appuser/apps/<myapp>/` + `/var/www/<myapp>/` untuk static/media |
| **User aplikasi** | User `app` (setara `sudo`, login SSH key-only) | User sistem `appuser` (`/usr/sbin/nologin`) + `sudoers.d` hanya untuk `systemctl restart` |
| **PostgreSQL** | **Shared (bersama-sama)** di host VPS atau 1 DB server: tiap app wajib punya `ROLE` dan `DATABASE` terpisah | **Dedicated (terpisah)** per app: container `db` sendiri di Compose atau managed/VPS DB terpisah |
| **Redis (Multi-App)** | **Shared** di 1 VPS: tiap app wajib memakai **nomor DB terpisah** (hindari `/0`), `global_keyprefix`, queue `-Q <myapp>`, nodename `-n <myapp>-worker@%H`, dan `KEY_PREFIX` cache (lihat `stack-redis`) | **Dedicated** per app: container/instance Redis terpisah antara broker (`noeviction`) dan cache (`allkeys-lru`) |
| **Nginx (Multi-App)** | **Host Nginx** pegang port 80/443, reverse proxy ke Unix socket (bare-metal) atau `127.0.0.1:<PORT>` (Compose) | Nginx container di Compose bind `80:80` & `443:443` (hanya jika 1 VPS = 1 stack Compose) |

## Panduan Detail

Isi lengkap dipecah per topik agar hanya bagian yang relevan dibaca. Buka file sesuai kebutuhan:

| File | Bagian | Baca saat |
|---|---|---|
| `references/server-initial-setup.md` | 2. Server Initial Setup (Opsi user `app` vs `appuser`, Swap, SSH, Shared vs Dedicated PostgreSQL); 3. Struktur Direktori (`/srv/` & `/home/`); 4. Deploy Aplikasi; 5. Gunicorn — systemd; 6. Celery Worker & Beat — systemd; 7. Nginx Reverse Proxy; 8. Load Balancing Multi-VPS | menyiapkan VPS, systemd, Nginx, atau PostgreSQL |
| `references/deployment-script-manual-semi-otomatis.md` | 9. Deployment Script (`deploy.sh` & `rollback.sh`); 11. Struktur Project Docker; 12. Dockerfile Multi-Stage; 13. `docker-compose.yml` (Dev); 14. `docker-compose.prod.yml` (Shared DB / Dedicated DB & Host Nginx) | menulis script deploy atau setup Docker Compose |
| `references/nginx-config-untuk-docker.md` | 15. Nginx Config untuk Docker (Single-App & Multi-App Host Nginx); 16. Operasional Docker Compose; 17. CI/CD GitHub Actions; 17b. PaaS Self-Hosted (Dokploy & Coolify); 19–22. Kubernetes Overview; 23. Tabel Keputusan | konfigurasi Nginx Docker, CI/CD, Dokploy/Coolify, atau referensi K8s |

---

# JALUR 1: Bare-Metal + systemd

## 10. Checklist Bare-Metal Deployment

- [ ] `DEBUG = False` di settings production; `manage.py check --deploy` bersih
- [ ] SSH: login root dan password dimatikan, hanya key; `fail2ban` dan `unattended-upgrades` aktif
- [ ] User aplikasi bukan root: pakai user `app` (sudo + SSH key-only) **atau** `appuser` (akun sistem tanpa shell login + `/etc/sudoers.d/` khusus restart service)
- [ ] `.env` permission `600`, tidak masuk Git
- [ ] Gunicorn jalan via Unix socket, bukan port langsung (lebih aman + cepat); jumlah worker disesuaikan vCPU (`2 * CPU + 1`, atau `2`–`3` di VPS kecil)
- [ ] systemd `Restart=on-failure` aktif untuk semua service; Celery Beat **maksimal 1 instance**
- [ ] Nginx block akses `.env`, `.git`
- [ ] SSL aktif via Certbot, auto-renewal terverifikasi
- [ ] Firewall (`ufw`) hanya allow port yang perlu (22, 80, 443)
- [ ] Static/media terbaca Nginx (`/srv/<myapp>/static/` dengan grup `www-data` mode `2750`, atau `/var/www/<myapp>/`) dan di-serve Nginx langsung
- [ ] Setiap unit systemd punya `RuntimeDirectory` sendiri; Celery worker `Type=simple`; rotasi log (`logrotate` atau `journald`) aktif agar disk tidak penuh
- [ ] Database & Redis tidak expose ke public internet (bind localhost, socket, atau VPC); pada PostgreSQL shared, tiap app punya `ROLE` & `DATABASE` terpisah; pada Redis shared, tiap app memakai nomor DB khusus + `global_keyprefix` + `-Q <myapp>` + `--hostname <myapp>-worker@%H` (lihat `stack-redis`)
- [ ] Pasca-deploy memverifikasi bukan hanya `/health` web, melainkan juga `celery inspect ping` (pastikan hanya worker milik aplikasi ini yang merespons, nol worker asing, nol `DuplicateNodenameWarning`)
- [ ] Header keamanan dan HSTS aktif setelah HTTPS berjalan
- [ ] Endpoint `/health/` tersedia untuk verifikasi pasca-deploy
- [ ] Backup database terjadwal dan **restore sudah pernah diuji** (lihat `stack-postgresql`)
- [ ] Deploy memakai tag/commit, versi sebelumnya tercatat, backup sebelum migrasi, `rollback.sh` siap

---

# JALUR 2: Docker Compose

## 18. Checklist Docker Compose Deployment

- [ ] Multi-stage build untuk image lebih kecil
- [ ] User non-root di dalam container; direktori `/app/staticfiles` dan `/app/media` sudah `chown` ke user container di `Dockerfile`
- [ ] `.dockerignore` mencegah `.env`, `.git`, `__pycache__` masuk image
- [ ] Volume named (bukan bind mount) untuk data persisten di production
- [ ] `restart: unless-stopped` di semua service kecuali job sekali jalan
- [ ] Resource limits (`memory`, `cpus`) di-set agar satu container tidak menghabiskan semua resource VPS
- [ ] Healthcheck didefinisikan untuk dependency (`db`, `redis`)
- [ ] Static files di-serve Nginx, bukan lewat Gunicorn/Django langsung
- [ ] Secrets via `.env` atau Docker secrets, tidak hardcode di `docker-compose.yml`
- [ ] Image di-tag dengan versi, bukan hanya `latest`, untuk rollback yang jelas; image dasar dan action CI pihak ketiga dipatok versinya (rantai pasok); untuk object storage S3-kompatibel gunakan Garage/SeaweedFS (lihat `stack-object-storage`)
- [ ] Hanya port 80/443 Nginx yang dipublikasikan: **Docker melewati UFW**, jadi port lain (`8000`, `5432`, `6379`, `9000`) tidak di-`ports:` publik; untuk multi-app di 1 VPS, bind `127.0.0.1:<PORT>:8000` dan proxy lewat Host Nginx
- [ ] Jika memakai **PostgreSQL shared di host**, nonaktifkan service `db` lokal, sambungkan lewat `host.docker.internal` (`extra_hosts: host-gateway`), dan batasi `pg_hba.conf` + UFW hanya untuk interface Docker
- [ ] Migrasi dijalankan sebagai job sekali jalan (`docker compose run --rm web python manage.py migrate`), bukan di command service `web`

## Varian: Dokploy / Coolify (PaaS Self-Hosted)

Gunakan saat menginginkan UI manajemen, auto-deploy dari Git, dan SSL Traefik otomatis di atas Docker Compose (lihat detail di `references/nginx-config-untuk-docker.md` bagian 17b):

- [ ] Pakai tipe **Docker Compose** (bukan single *Application*) bila stack memiliki `web`, `celery_worker`, `celery_beat`, dan `redis`; **jangan** tambah container `nginx` karena routing ditangani Traefik
- [ ] Jika di VPS yang sama sudah ada Host Nginx (`80`/`443`), pindahkan port Traefik ke port non-standar (`8080`/`8443`), bind UI ke `127.0.0.1:<PORT>`, dan proxy via Host Nginx
- [ ] Pakai **WhiteNoise** untuk `/static/` (karena Traefik langsung ke Gunicorn) dan object storage S3-kompatibel untuk `/media/`
- [ ] Jalankan `migrate` di **Pre-deploy / Release Command** atau *one-off command*, bukan di `CMD` service `web`
- [ ] Untuk PostgreSQL shared antar app, hubungkan lewat Docker network bersama (`dokploy-network` / `coolify`) dengan `ROLE` & `DATABASE` terpisah per app, dan aktifkan **Scheduled S3 Backup**

---

# JALUR 3: Kubernetes (Overview — Referensi Masa Depan)

> **Catatan:** Bagian ini sengaja ringkas. Kubernetes baru relevan ketika kebutuhan sudah jelas: multi-node auto-scaling, traffic sangat tinggi dengan pola tidak terduga, atau butuh self-healing infrastructure tingkat lanjut. Untuk aplikasi tunggal dengan tim kecil, jalur 1 atau 2 di atas sudah cukup.

## Referensi Cepat

| Kebutuhan | Bare-metal | Docker Compose | Kubernetes |
|---|---|---|---|
| Restart service | `systemctl restart <name>` | `docker compose restart <svc>` | `kubectl rollout restart deployment/<name>` |
| Lihat log | `journalctl -u <name> -f` | `docker compose logs -f <svc>` | `kubectl logs -f deployment/<name>` |
| Scale instance | Tambah worker manual | `docker compose up -d --scale web=3` | `kubectl scale deployment/<name> --replicas=3` |
| Rollback | `scripts/rollback.sh` (checkout versi sebelumnya) | Re-deploy image tag lama | `kubectl rollout undo` |
| SSL | Certbot manual | Certbot