---
name: tool-rakit-uat
description: >-
  Susun rencana User Acceptance Test untuk tiket atau fitur RAKIT dan flow E2E
  Playwright yang kompatibel dengan Playwright Runner RAKIT (rekaman video dan
  tangkapan layar sebagai bukti, dikirim lewat rakit verify). Pakai saat user
  mengetik /rakit-uat, minta "rencana UAT", "skenario uji penerimaan", atau "flow
  E2E" di proyek RAKIT setelah G2. Bukan untuk unit test (bagian implementasi)
  atau rilis.
metadata:
  version: "2.1.0"
  status: active
  domain: tool
  type: tool
  phase: verify
  roles: "qa-engineer, developer, product-owner"
  tags: "rakit, uat, e2e, playwright, g2, evidence"
  inputs: "user story + acceptance criteria; tiket"
  outputs: "docs/uat/<fitur>.md, runners/flows/<fitur>.spec.ts, render HTML, bukti uji"
  requires: "tool-rakit"
  next: "tool-rakit-release"
  dependencies: "Playwright + Playwright Runner RAKIT; rakit-cli (diverifikasi pada 3.3.5); qa-uat-release; doc-html-render"
  limitations: "Tidak menggantikan uji manual oleh user bisnis. Folder runner dan e2e_command mengikuti rakit.yaml proyek; contoh jalur di sini adalah bawaan, bukan jaminan."
  example: "Susun rencana UAT dan flow E2E fitur cuti"
  last-reviewed: "2026-12-03"
---

# RAKIT: UAT dan E2E

> **Pagar rahasia:** jangan membuka, mengutip, mencetak, atau mengirim `.env*`, `*.pem`, `*.key`, token, folder `secrets/`, dan `.rakit/workspace.json` (memuat token API), termasuk saat mencari konteks. Lihat `tool-rakit`.

1. **Skenario dari AC**: tiap acceptance criterion menjadi minimal satu skenario UAT (langkah, data
   uji, hasil yang diharapkan, lulus/gagal). Tambahkan skenario negatif untuk error dan izin akses.
   Padankan dengan `qa-uat-release` bila proyek memakai format UAT umum.
2. **Dokumen**: `docs/uat/<fitur>.md` dengan tabel skenario, data uji (tanpa data produksi atau
   data pribadi asli), dan kolom tanda tangan penguji. Render HTML dengan `doc-html-render`
   (`--logo-text UAT`).
3. **Flow E2E**: `runners/flows/<fitur>.spec.ts` untuk Playwright Runner RAKIT (cek `e2e_dir` dan
   `e2e_command` di `rakit.yaml`; periksa dulu folder dan konfigurasi yang ada, jangan membuat
   struktur baru bila proyek sudah punya). Pakai selector stabil (role/label/test id), satu flow per
   alur user nyata, dan aktifkan rekaman video dan tangkapan layar.
4. **Jalankan** bila runner tersedia: `rakit verify --e2e` (menjalankan `verification.e2e_command`).
   Simpan hasil ke `verification.evidence_dir` (mis. `test-results/{ticket}`; diekspor sebagai
   `RAKIT_EVIDENCE_DIR`), atau lampirkan dengan `--evidence-file`. Hanya rekaman dan tangkapan layar
   **asli**; jangan merender gambar dari teks. Tanpa runner: katakan flow belum dijalankan.
5. **Video**: bawaan hanya dicatat (nama, ukuran, sha256, jalur); peninjau bisa memintanya dari
   layar UAT, lalu `rakit evidence sync` (atau `rakit verify`) mengunggahnya. `--upload-video` untuk
   langsung mengunggah. Pastikan video tidak masuk repositori (`*.mp4`/`*.webm` otomatis di .gitignore).
6. Laporkan skenario yang belum otomatis dan perlu diuji manual, dan hasil tiap flow yang
   dijalankan dengan jujur (gagal tetap dilaporkan).

## Checklist

- [ ] Tiap AC punya skenario; ada skenario negatif
- [ ] Data uji tanpa data pribadi asli
- [ ] Flow memakai selector stabil; konfigurasi runner proyek diikuti
- [ ] Bukti asli (bukan gambar buatan); video tidak ter-commit
- [ ] Skenario manual dan flow yang belum dijalankan disebut

## Keluaran akhir (serah terima)

```yaml
rakit_uat:
  uat_doc: "docs/uat/<fitur>.md"
  e2e_flow: "<path>|belum"
  scenarios: {total: <angka>, otomatis: <angka>, manual: <angka>}
  run: "lulus|gagal|tidak dijalankan: <alasan>"
  evidence: ["<berkas>"]
```
