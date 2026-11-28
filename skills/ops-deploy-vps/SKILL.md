---
name: ops-deploy-vps
description: >-
  Panduan deploy aplikasi Django ke VPS: memilih jalur (bare-metal + systemd, container Compose, Kubernetes ringan), setup server yang aman, Gunicorn, Celery worker dan beat, Nginx dengan SSL, load balancing multi-VPS, script deploy, checklist keamanan, dan rollback. Pakai saat menyiapkan server baru, deploy atau redeploy, menulis unit systemd atau konfigurasi Nginx, atau memilih strategi deployment. Perintah ber-hak admin selalu dikonfirmasi ke user sebelum dijalankan.
metadata:
  version: "2.0.1"
  status: active
  domain: ops
  type: process
  phase: release
  roles: "devops, developer"
  tags: "deploy, vps, systemd, nginx, gunicorn, ssl, docker, kubernetes"
  inputs: "aplikasi siap rilis, akses server, domain"
  outputs: "server terkonfigurasi, service berjalan, langkah rollback"
  security-reviewed: "SEC-PRIVILEGE"
  dependencies: "Akses SSH ke server, domain, aplikasi Django siap rilis; konfirmasi user untuk perintah sudo"
  limitations: "Fokus VPS + systemd/Compose; Kubernetes hanya ringkas; tidak mengelola DNS/cloud provider"
  example: "Siapkan deploy aplikasi Django ke VPS Ubuntu baru dengan Nginx dan SSL"
  last-reviewed: "2026-11-28"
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

> **Cara memakai**: prinsip dan checklist di file ini selalu berlaku. Detail per topik ada di `references/` (lihat tabel Panduan Detail); baca hanya bagian yang sedang dikerjakan. Konvensi proyek (`AGENTS.md`, `CLAUDE.md`, ADR) menang jika berbeda dengan skill ini.

## 1. Tiga Jalur Deployment — Kapan Pakai Yang Mana

| Jalur | Kapan Dipakai | Kompleksitas | Rekomendasi |
|---|---|---|---|
| **Bare-metal + systemd** | VPS tunggal, tim kecil, butuh kontrol penuh & resource minim | Rendah | ✅ Jalur utama untuk VPS tunggal |
| **Docker Compose** | Butuh konsistensi dev↔prod, multi-service kompleks, mudah pindah VPS | Sedang | 🔜 Direkomendasikan untuk produk baru |
| **Kubernetes** | Multi-server, auto-scaling, traffic sangat tinggi, tim DevOps dedicated | Tinggi | 📌 Referensi masa depan, belum diprioritaskan |

> **Prinsip:** Jangan loncat ke Kubernetes hanya karena terdengar canggih. Kompleksitas operasional K8s tidak sepadan kecuali benar-benar butuh auto-scaling multi-node. Untuk aplikasi tunggal dengan tim kecil, bare-metal/systemd atau Docker Compose sudah lebih dari cukup.

---

# JALUR 1: Bare-Metal + systemd

## Panduan Detail

Isi lengkap dipecah per topik agar hanya bagian yang relevan dibaca. Buka file sesuai kebutuhan:

| File | Bagian | Baca saat |
|---|---|---|
| `references/server-initial-setup.md` | 2. Server Initial Setup; 3. Struktur Direktori Production; 4. Deploy Aplikasi; 5. Gunicorn — systemd Service; 6. Celery Worker & Beat — systemd Service; 7. Nginx Reverse Proxy; 8. Load Balancing Multi-VPS | mengerjakan topik tersebut |
| `references/deployment-script-manual-semi-otomatis.md` | 9. Deployment Script (Manual/Semi-Otomatis); 11. Struktur Project; 12. Dockerfile — Multi-Stage Build; 13. docker-compose.yml — Development; 14. docker-compose.prod.yml — Production Override | mengerjakan topik tersebut |
| `references/nginx-config-untuk-docker.md` | 15. Nginx Config untuk Docker; 16. Operasional Docker Compose; 17. CI/CD — GitHub Actions untuk Docker; 19. Kapan Pertimbangkan Kubernetes; 20. Konsep Dasar yang Perlu Dipahami; 21. Contoh Dasar — Deployment Django; 22. Opsi Managed Kubernetes (Jika Saatnya Tiba); 23. Tabel Keputusan: Pilih Jalur Mana | mengerjakan topik tersebut |

## 10. Checklist Bare-Metal Deployment

- [ ] `DEBUG = False` di settings production
- [ ] User aplikasi bukan root (`appuser`)
- [ ] `.env` permission `600`, tidak masuk Git
- [ ] Gunicorn jalan via Unix socket, bukan port langsung (lebih aman + cepat)
- [ ] systemd `Restart=on-failure` aktif untuk semua service
- [ ] Nginx block akses `.env`, `.git`
- [ ] SSL aktif via Certbot, auto-renewal terverifikasi
- [ ] Firewall (`ufw`) hanya allow port yang perlu (22, 80, 443)
- [ ] Static files di-serve Nginx langsung, bukan lewat Gunicorn
- [ ] Database & Redis tidak expose ke public internet (bind localhost atau VPC)

---

# JALUR 2: Docker Compose

## 18. Checklist Docker Compose Deployment

- [ ] Multi-stage build untuk image lebih kecil
- [ ] User non-root di dalam container
- [ ] `.dockerignore` mencegah `.env`, `.git`, `__pycache__` masuk image
- [ ] Volume named (bukan bind mount) untuk data persisten di production
- [ ] `restart: unless-stopped` di semua service kecuali job sekali jalan
- [ ] Resource limits (`memory`, `cpus`) di-set agar satu container tidak menghabiskan semua resource VPS
- [ ] Healthcheck didefinisikan untuk dependency (db, redis)
- [ ] Static files di-serve Nginx, bukan lewat Gunicorn/Django langsung
- [ ] Secrets via `.env` atau Docker secrets, tidak hardcode di `docker-compose.yml`
- [ ] Image di-tag dengan versi, bukan hanya `latest`, untuk rollback yang jelas

---

# JALUR 3: Kubernetes (Overview — Referensi Masa Depan)

> **Catatan:** Bagian ini sengaja ringkas. Kubernetes baru relevan ketika kebutuhan sudah jelas: multi-node auto-scaling, traffic sangat tinggi dengan pola tidak terduga, atau butuh self-healing infrastructure tingkat lanjut. Untuk aplikasi tunggal dengan tim kecil, jalur 1 atau 2 di atas sudah cukup.

## Referensi Cepat

| Kebutuhan | Bare-metal | Docker Compose | Kubernetes |
|---|---|---|---|
| Restart service | `systemctl restart <name>` | `docker compose restart <svc>` | `kubectl rollout restart deployment/<name>` |
| Lihat log | `journalctl -u <name> -f` | `docker compose logs -f <svc>` | `kubectl logs -f deployment/<name>` |
| Scale instance | Tambah worker manual | `docker compose up -d --scale web=3` | `kubectl scale deployment/<name> --replicas=3` |
| Rollback | Git revert + redeploy | Re-deploy image tag lama | `kubectl rollout undo` |
| SSL | Certbot manual | Certbot + volume mount | cert-manager |

---

*Lihat skill `stack-django` untuk konfigurasi settings, skill `stack-celery` untuk worker config, dan skill `stack-postgresql` untuk strategi backup database.*
