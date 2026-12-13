---
name: ops-incident-runbook
description: 'SOP penanganan insiden produksi dan postmortem untuk aplikasi web di VPS (Docker Compose, systemd, Nginx, Django/Gunicorn, Celery, Redis, PostgreSQL): triase 5 menit, pengumpulan bukti sebelum restart, playbook gejala umum (502/504, OOM kill, disk penuh, Celery stuck, PostgreSQL lock/koneksi habis), mitigasi dan rollback aman, verifikasi pemulihan, serta blameless postmortem. Pakai saat server produksi down, lambat mendadak, error 502/504, RAM/disk penuh, worker macet, butuh rollback darurat, atau menyusun laporan postmortem insiden. Bukan untuk setup server awal/deploy rutin (pakai ops-deploy-vps) dan bukan untuk rilis versi/changelog (pakai ops-release).'
metadata:
    dependencies: Akses baca log/status server (SSH/terminal) atau log yang ditempelkan pengguna; perintah berhak admin selalu dikonfirmasi ke user sebelum dijalankan
    domain: ops
    example: Server produksi tiba-tiba 502 dan RAM penuh setelah deploy, bantu triase cepat, stabilkan layanan, lalu buat postmortem singkat
    inputs: gejala insiden (error HTTP, log, metrik VPS, waktu mulai kejadian); perubahan/deploy terakhir bila ada
    last-reviewed: "2026-12-12"
    limitations: Diagnosis akurat bergantung pada log dan metrik nyata yang diberikan; tidak pernah menjalankan perintah destruktif atau restart produksi tanpa konfirmasi eksplisit pengguna
    outputs: langkah triase terurut, rekomendasi mitigasi/rollback aman, dan draf laporan postmortem singkat (docs/incidents/)
    phase: operate
    roles: devops, developer
    status: active
    tags: incident, runbook, troubleshooting, postmortem, vps, nginx, postgresql, celery, rollback
    type: process
    version: 1.0.0
---
# Ops Incident Runbook

Panduan triase cepat, stabilisasi layanan, rollback aman, dan blameless postmortem saat aplikasi produksi di VPS mengalami gangguan. Fokus pada urutan kerja yang tenang, berbasis bukti, dan aman dari kerusakan lanjutan.

## Prinsip Penanganan Insiden

- **Stabilkan layanan dulu, bedah akar masalah belakangan.** Prioritas pertama adalah mengembalikan layanan agar pengguna bisa bekerja kembali, bukan langsung menambal bug kode di server produksi.
- **Ambil bukti sebelum restart.** Restart menghapus state memori, antrean koneksi, dan jejak proses bermasalah. Selalu simpan snapshot log dan penggunaan resource sebelum me-restart layanan apa pun.
- **Konfirmasi sebelum aksi berisiko.** Setiap perintah yang me-restart service, memutus koneksi database, menghapus berkas, atau melakukan rollback wajib dijelaskan dampaknya dan disetujui user terlebih dahulu.
- **Jangan hotfix liar di produksi.** Perubahan kode permanen tetap harus lewat repositori git, test, dan jalur deploy normal setelah layanan stabil.

## Kapan Digunakan

- Aplikasi produksi tidak bisa diakses, mengembalikan HTTP `502`/`503`/`504`, atau mengalami lonjakan error `500`.
- VPS melambat drastis, kehabisan RAM (OOM kill), atau disk hampir penuh.
- Antrean Celery/Redis menumpuk, worker mati, atau PostgreSQL mengalami lock dan kehabisan koneksi.
- Perlu memutuskan apakah harus rollback setelah deploy atau menyusun laporan postmortem pasca-insiden.

## Alur Kerja

### 1. Triase 5 Menit (Klasifikasi & 4 Sinyal Vital)

Tentukan tingkat keparahan terlebih dahulu agar respons proporsional:

- **SEV-1 (Kritis):** Layanan utama mati total atau terjadi kebocoran/kerusakan data.
- **SEV-2 (Tinggi):** Fitur inti gagal atau latensi ekstrem, tetapi layanan masih sebagian berjalan.
- **SEV-3 (Sedang):** Gangguan minor, background job tertunda, tidak memblokir pengguna utama.

Kumpulkan 4 sinyal vital secara read-only sebelum mengambil tindakan ubah apa pun:

1. **Resource VPS:** Cek RAM, disk, inode, beban CPU, dan jejak OOM (`free -h`, `df -h`, `df -i`, `uptime`, `dmesg -T | grep -i -E "oom|killed"`).
2. **Status Layanan/Kontainer:** Cek proses yang mati atau restart berulang (`docker compose ps` atau `systemctl status`).
3. **Log Reverse Proxy (Nginx):** Ambil 50-100 baris terakhir log error untuk membedakan masalah upstream mati, timeout, atau SSL.
4. **Log Aplikasi & Worker:** Ambil 100 baris terakhir log Gunicorn/web dan Celery/worker, serta catat apakah ada deploy atau perubahan konfigurasi dalam 24 jam terakhir.

### 2. Playbook Gejala Umum

Cocokkan temuan triase dengan pola berikut:

- **Nginx 502 Bad Gateway / 504 Gateway Timeout:**
  - `502`: Pastikan container/service aplikasi menyala dan mendengarkan port/socket yang sama dengan konfigurasi upstream Nginx.
  - `504`: Aplikasi hidup tetapi terlalu lambat merespons. Periksa apakah worker Gunicorn penuh atau ada query PostgreSQL yang menggantung.

- **OOM Kill / RAM Penuh:**
  - Pastikan proses mana yang dimatikan kernel lewat `dmesg`.
  - Penyebab umum: concurrency worker terlalu tinggi, proses headless browser (Playwright/Chromium) menumpuk, atau model AI lokal memakan memori.
  - Turunkan batas concurrency/worker terlebih dahulu sebelum menyalakan ulang agar tidak langsung OOM kembali.

- **Disk Penuh (`df -h` >= 95%):**
  - Cari direktori terbesar secara aman (`du -h --max-depth=2 /var/log` dan `docker system df`).
  - Bersihkan hanya file aman: log aplikasi/Nginx lama yang sudah terotasi, cache build Docker tidak terpakai, atau file sementara/dataset yang melewati TTL.
  - **Dilarang keras** menghapus isi direktori data atau `pg_wal` PostgreSQL secara manual.

- **Celery Antre Panjang / Worker Stuck:**
  - Cek kesehatan Redis (memori penuh atau koneksi ditolak) dan status worker aktif (`celery -A <app> inspect ping` dan `inspect active`).
  - Jika satu jenis task rusak terus-menerus memicu retry loop, jeda/batasi queue tersebut daripada langsung melakukan purge seluruh antrean (purge menghapus job sah yang menunggu).

- **PostgreSQL Lambat / Koneksi Habis / Lock:**
  - Periksa query aktif dan transaksi menggantung lewat `pg_stat_activity` (cari `state = 'active'` berdurasi lama atau `idle in transaction`).
  - Untuk memutus query macet, gunakan `SELECT pg_cancel_backend(<pid>);` dulu, dan hanya gunakan `pg_terminate_backend(<pid>)` jika cancel tidak berhasil. Jangan pernah memakai `kill -9` pada proses PostgreSQL.

### 3. Mitigasi & Rollback Aman

- **Jika insiden terjadi tepat setelah deploy:** Prioritaskan **rollback ke image/tag versi `N-1`**. Sebelum rollback, pastikan migrasi database terbaru bersifat kompatibel mundur (tidak menghapus/mengubah tipe kolom yang masih dipakai versi `N-1`).
- **Jika insiden akibat lonjakan trafik, bot, atau runaway job:** Aktifkan rate-limit di Nginx/Cloudflare, jeda scheduler/cron bermasalah, atau blokir sumber pemicu di level aplikasi/proxy.

### 4. Verifikasi Pemulihan

Jangan nyatakan insiden selesai sebelum seluruh cek berikut hijau:

- Endpoint utama dan health check mengembalikan HTTP `200` secara konsisten.
- Satu alur bisnis inti (mis. login, baca/simpan data, atau satu task background) berjalan normal dari awal sampai akhir.
- Log error dan metrik RAM/CPU/disk terpantau stabil minimal 5-10 menit tanpa lonjakan ulang.

### 5. Blameless Postmortem Ringkas

Setelah layanan tenang (untuk semua SEV-1 dan SEV-2), tulis laporan 1 halaman di `docs/incidents/YYYY-MM-DD-<slug>.md` dengan fokus pada perbaikan sistem, bukan menyalahkan orang:

- **Ringkasan & Dampak:** Apa yang terjadi, berapa lama durasi, siapa yang terdampak.
- **Kronologi Singkat:** Waktu deteksi, tindakan triase, waktu stabilisasi, waktu pulih penuh.
- **Akar Masalah:** Gunakan analisis singkat *5 Whys* berbasis bukti log/metrik.
- **Hal yang Berjalan Baik:** Misalnya backup siap, alert cepat, atau rollback mulus.
- **Action Items (maks. 3-5 butir):** Perbaikan konkret (alert baru, batas concurrency, migrasi aman, uji beban) lengkap dengan target tindak lanjut.

## Gotchas

- **Jangan jalankan `docker system prune -a --volumes` saat panik:** Opsi `--volumes` dapat menghapus volume database yang sedang berhenti.
- **Jangan pernah `rm -rf` pada folder `pg_wal` atau `pgdata`:** Menghancurkan integritas PostgreSQL dan membuat database gagal start.
- **Jangan restart berulang tanpa baca log:** Restart hanya menyembunyikan gejala selama beberapa menit jika penyebabnya (OOM, disk penuh, retry loop) belum ditangani.
- **Jangan lupa mematikan mode maintenance/debug:** Setelah darurat selesai, pastikan `DEBUG=False` dan halaman maintenance telah dicabut.

## Checklist Penutupan Insiden

- [ ] Bukti awal (log, metrik RAM/disk/proses) sudah diamankan sebelum restart/mitigasi
- [ ] Semua perintah berisiko/admin telah dikonfirmasi ke pengguna sebelum dieksekusi
- [ ] Layanan terverifikasi pulih (HTTP 200, alur inti jalan, stabil 5-10 menit)
- [ ] Tidak ada hotfix liar tertinggal di server produksi tanpa tercatat di git
- [ ] Laporan postmortem dan 3-5 action items sudah ditulis (untuk SEV-1/SEV-2)
