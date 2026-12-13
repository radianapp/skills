---
tags: [ops-incident-runbook]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, Write]
---

Insiden SEV-1 tadi sudah pulih penuh. Berikut datanya:
- Durasi: 12 Des 2026 pukul 10:00 - 10:45 WIB (45 menit), seluruh pengguna tidak bisa login dan menyimpan data.
- Kronologi: 10:00 alert 504 masuk; 10:05 triase `pg_stat_activity` menemukan 95 koneksi `idle in transaction` dari worker baru; 10:20 diputuskan `pg_cancel_backend` lalu rollback ke versi N-1; 10:35 koneksi turun normal; 10:45 verifikasi stabil 10 menit selesai.
- Penyebab: deploy terbaru membuka transaksi database sebelum memanggil API eksternal tanpa timeout.

Tolong buatkan laporan postmortem di `docs/incidents/2026-12-12-pg-connection-exhausted.md`.
