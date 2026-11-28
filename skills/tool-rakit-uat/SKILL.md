---
name: tool-rakit-uat
description: >-
  Susun rencana User Acceptance Test untuk tiket atau fitur RAKIT dan flow E2E
  Playwright yang kompatibel dengan Playwright Runner RAKIT (rekaman video
  sebagai bukti). Pakai saat user mengetik /rakit-uat, minta "rencana UAT",
  "skenario uji penerimaan", atau "flow E2E" di proyek RAKIT setelah G2. Bukan
  untuk unit test (bagian implementasi) atau rilis.
metadata:
  version: "2.0.1"
  status: active
  domain: tool
  type: tool
  phase: verify
  roles: "qa-engineer, developer, product-owner"
  tags: "rakit, uat, e2e, playwright, g2"
  inputs: "user story + acceptance criteria; tiket"
  outputs: "docs/uat/<fitur>.md, runners/flows/<fitur>.spec.ts, render HTML"
  requires: "tool-rakit"
  next: "tool-rakit-release"
  dependencies: "Playwright + Playwright Runner RAKIT"
  limitations: "Tidak menggantikan uji manual oleh user bisnis"
  example: "Susun rencana UAT dan flow E2E fitur cuti"
  last-reviewed: "2026-11-28"
---

# RAKIT: UAT dan E2E

> **Pagar rahasia:** jangan membuka, mengutip, atau mengirim `.env*`, `*.pem`, `*.key`,
> token, atau folder `secrets/`, termasuk saat mencari konteks. Lihat `tool-rakit`.

1. **Skenario dari AC**: setiap acceptance criterion menjadi minimal satu skenario UAT
   (langkah, data uji, hasil yang diharapkan, lulus/gagal). Tambahkan skenario negatif
   untuk error dan izin akses.
2. **Dokumen**: `docs/uat/<fitur>.md` dengan tabel skenario, data uji (tanpa data produksi
   atau data pribadi asli), dan kolom tanda tangan penguji. Render HTML dengan
   `doc-html-render` (`--logo-text UAT`).
3. **Flow E2E**: `runners/flows/<fitur>.spec.ts` untuk Playwright Runner RAKIT. Gunakan
   selector yang stabil (role/label/test id), satu flow per alur user nyata, dan aktifkan
   rekaman video sebagai bukti.
4. **Jalankan** bila runner tersedia, lalu lampirkan ringkasan hasil dan lokasi rekaman.
5. Laporkan skenario yang belum otomatis dan perlu diuji manual.
