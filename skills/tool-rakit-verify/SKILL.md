---
name: tool-rakit-verify
description: >-
  Jalankan verifikasi lokal gerbang G2 RAKIT: cek to-do TASKS.md, lint, test,
  coverage, dan rakit verify, lalu ajukan tiket ke QA/UAT dengan laporan hasil.
  Pakai saat implementasi tiket RAKIT selesai, saat user mengetik
  /rakit-verify, atau bertanya "siap QA?". Bukan untuk membuat rencana UAT
  (pakai tool-rakit-uat) atau rilis (tool-rakit-release).
metadata:
  version: "2.0.1"
  status: active
  domain: tool
  type: tool
  phase: verify
  roles: "developer, qa-engineer, lead-agent"
  tags: "rakit, quality-gate, g2, lint, test"
  inputs: "tiket aktif; perintah lint/test proyek"
  outputs: "hasil verifikasi; tiket berstatus siap QA atau daftar perbaikan"
  requires: "tool-rakit"
  next: "tool-rakit-uat"
  dependencies: "RAKIT CLI; perintah lint/test proyek"
  limitations: "Tidak membuat rencana UAT atau merilis"
  example: "Tiket W-001 sudah selesai, verifikasi G2"
  last-reviewed: "2026-11-28"
---

# RAKIT: Verifikasi G2

> **Pagar rahasia:** jangan membuka, mengutip, atau mengirim `.env*`, `*.pem`, `*.key`,
> token, atau folder `secrets/`, termasuk saat mencari konteks. Lihat `tool-rakit`.

1. **To-do**: semua to-do tiket di `TASKS.md` `[x]`. Jika belum, berhenti dan sebutkan sisanya.
2. **Lint & format**: pakai perintah dari konvensi proyek (`AGENTS.md`, `pyproject.toml`,
   `package.json`, dll.).
3. **Test**: jalankan seluruh test yang relevan; catat jumlah lulus/gagal dan coverage
   bila tersedia. Test gagal = berhenti, perbaiki, ulangi.
4. **RAKIT**: `rakit verify`.
5. **Laporan** ke user dan server (`rakit_sync_progress`):

| Pemeriksaan | Hasil |
|---|---|
| To-do | 8/8 |
| Lint | bersih |
| Test | 42 lulus, 0 gagal, coverage 87% |
| rakit verify | lulus |

6. Jika semua lulus, nyatakan tiket siap QA/UAT dan sarankan `tool-rakit-uat` untuk
   perubahan yang terlihat user. Jangan menyatakan lulus untuk langkah yang tidak dijalankan.
