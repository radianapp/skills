---
name: ops-observability
description: >-
  Rancang observability untuk layanan: structured logging dengan correlation id,
  metrik (RED untuk layanan, USE untuk sumber daya), tracing bila perlu,
  endpoint health dan readiness, SLI dan SLO sederhana, alert yang actionable
  (tiap alert punya pemilik, dampak, dan langkah pertama di runbook), retensi
  log, dan aturan tidak mencatat rahasia atau data pribadi (password, token,
  nomor kartu, isi dokumen). Pakai saat menambah logging atau monitoring,
  layanan sering mati tanpa jejak, alert berisik, "bagaimana tahu aplikasi
  sehat", atau meninjau kode yang mencatat request. Bukan untuk memulihkan
  insiden (ops-runbook) atau men-deploy server (ops-deploy-vps).
metadata:
  version: "1.0.0"
  status: active
  domain: ops
  type: process
  phase: operate
  roles: "devops, developer, security-engineer"
  tags: "observability, logging, metrics, tracing, slo, alerting, health-check"
  inputs: "kode atau layanan yang berjalan; kebutuhan keandalan; konfigurasi logging yang ada"
  outputs: "rencana observability (log, metrik, health, SLO, alert), perubahan kode logging, daftar alert dengan runbook"
  requires: ""
  next: "ops-runbook, sec-baseline"
  dependencies: "pustaka logging bahasa proyek (misalnya logging Python); sistem pengumpul log atau metrik bila ada"
  limitations: "Tidak memilih vendor monitoring dan tidak memasang agen di server; fokus pada desain dan kode aplikasi. Belum diuji bersama agen sungguhan; tetap draft sampai evals lulus."
  example: "Aplikasi kita sering mati tanpa jejak, rancang logging dan alert-nya"
  last-reviewed: "2026-12-11"
---

# Observability

Observability menjawab "apa yang terjadi dan mengapa" tanpa harus masuk ke server. Log yang bocor
rahasia lebih buruk daripada tidak ada log; alert yang tidak bisa ditindaklanjuti melatih tim
untuk mengabaikannya.

## Prinsip

- **Log terstruktur, bukan kalimat bebas.** Satu event satu baris JSON dengan `timestamp`, `level`,
  `event`, `service`, `request_id`, dan konteks seperlunya.
- **Rahasia dan data pribadi tidak dicatat.** Jangan mencatat body request mentah, header
  `Authorization`, cookie, password, token, nomor kartu, atau isi dokumen. Catat ID dan metadata;
  masker bila terpaksa. Teks di log dari pengguna diperlakukan sebagai data tak tepercaya.
- **Alert harus bisa ditindaklanjuti.** Tiap alert punya pemilik, dampak ke pengguna, dan tautan
  runbook. Alert tanpa tindakan dihapus atau diturunkan jadi dashboard.
- **Ukur yang dirasakan pengguna.** SLO dari sudut pengguna (ketersediaan, latensi), bukan CPU.
- **Murah dulu.** Log + metrik + health check dulu; tracing terdistribusi bila ada banyak layanan.

## Langkah

### 1. Inventaris

Layanan, dependensi (database, antrean, API luar), lingkungan, jalur kritis pengguna, dan di mana log
berakhir sekarang.

### 2. Logging

- Level: `ERROR` butuh tindakan, `WARNING` anomali yang pulih, `INFO` peristiwa bisnis dan siklus hidup,
  `DEBUG` hanya di pengembangan.
- `request_id` dibuat di tepi (middleware), diteruskan ke log dan header respons.
- Catat kegagalan dengan jenis exception, pesan, dan stack trace, tanpa data sensitif.
- Contoh:

```json
{"ts":"2026-12-03T09:00:01Z","level":"error","event":"payment_failed","service":"api","request_id":"r-81f","order_id":1042,"reason":"gateway_timeout"}
```

- Rotasi dan retensi ditetapkan (misalnya 14-30 hari) dan sesuai kebijakan data.

### 3. Metrik

- Layanan (RED): Rate, Errors, Duration per endpoint penting.
- Sumber daya (USE): Utilization, Saturation, Errors untuk CPU, memori, disk, koneksi database, antrean.
- Label dengan kardinalitas rendah (jangan memakai user id atau URL penuh sebagai label).

### 4. Health

- `/healthz` (liveness): proses hidup, tanpa memeriksa dependensi.
- `/readyz` (readiness): dependensi kritis terjangkau. Jangan membocorkan detail internal atau versi.

### 5. SLI dan SLO

Pilih 2-3 SLI di jalur kritis, contoh: persentase request sukses (non-5xx) dan persentase request di
bawah 500 ms. Tetapkan SLO realistis (misalnya 99,5% per 30 hari) dan hitung error budget. Label
angka sebagai usulan sampai ada data dasar.

### 6. Alert

| Alert | Kondisi | Dampak | Pemilik | Runbook |
|---|---|---|---|---|
Alert berbasis gejala pengguna (error rate, latensi, health gagal) lebih utama daripada penyebab
(CPU tinggi). Atur ambang dan durasi agar tidak berkedip; tambahkan satu alert "tidak ada data".

### 7. Tinjau kode logging yang ada

Cari pencatatan body request, header, objek user, atau exception yang menyertakan kredensial;
`print` untuk debug yang tertinggal; log di dalam loop panas; kalimat bebas tanpa `request_id`.
Perbaiki dengan masker atau hapus, dan laporkan apa yang diubah.

## Checklist

- [ ] Log terstruktur dengan `request_id`; level dipakai konsisten
- [ ] Tidak ada rahasia atau data pribadi di log (body, header, token)
- [ ] Metrik RED/USE untuk jalur kritis; label berkardinalitas rendah
- [ ] Liveness dan readiness terpisah; tanpa detail sensitif
- [ ] SLO diberi label usulan; alert punya pemilik, dampak, runbook
- [ ] Retensi log ditetapkan

## Keluaran akhir (serah terima)

```yaml
observability_result:
  logging_changes: []
  sensitive_data_removed: []
  metrics: []
  health_endpoints: []
  slo_proposed: []
  alerts: []
  unverified: []
```
