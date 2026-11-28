---
name: dev-ai-assisted-workflow
description: >-
  Alur kerja harian coding dan debug bersama AI: brief fitur, rencana
  implementasi sebelum kode kompleks, dokumentasi inline (docstring, keputusan
  teknis, penanda titik kritis), walkthrough mandiri, test, commit, serta
  debug berbasis root cause dan onboarding ke codebase. Pakai saat membuat
  fitur baru, memperbaiki bug, atau mulai bekerja di project yang belum
  dikenal. Bukan untuk menulis PRD/ADR (pakai product-*/arch-*) atau pola
  desain kode (pakai dev-code-patterns).
metadata:
  version: "1.0.0"
  status: active
  domain: dev
  type: process
  phase: build
  roles: "developer, lead-agent"
  tags: "coding, debug, workflow, inline-docs, onboarding, implementation-plan"
  inputs: "brief fitur atau laporan bug; konvensi proyek (AGENTS.md)"
  outputs: "rencana implementasi, kode terdokumentasi, test, commit, catatan root cause"
  next: "doc-module, qa-quality-gate"
  dependencies: "Git; perintah test proyek"
  limitations: "Tidak menentukan stack; konvensi proyek menang bila berbeda"
  example: "Tambahkan fitur export CSV di modul laporan"
  last-reviewed: "2026-11-28"
---

# Development AI-Assisted

Tujuan: kode yang dibuat bersama AI tetap **dipahami** developer, terdokumentasi, dan aman
di-review. Konvensi proyek (`AGENTS.md`, `CONTRIBUTING.md`) menang bila berbeda.

## 1. Fitur Baru

1. **Brief.** Pastikan empat hal jelas; tanyakan yang kosong, jangan diasumsikan:
   ```text
   FITUR: <nama>        TUJUAN: <hasil yang diinginkan>
   MODUL: <bagian kode yang disentuh>   BATASAN: <teknis, waktu, kompatibilitas>
   ```
2. **Rencana dulu untuk kode kompleks** (lebih dari ~30 baris, menyentuh lebih dari dua
   model/modul, atau mengubah data). Tampilkan lalu tunggu persetujuan bila user memintanya:
   ```text
   ## RENCANA IMPLEMENTASI
   - [ ] Langkah 1 ... (file yang disentuh)
   - Risiko / dampak ke modul lain: ...
   - Test yang akan ditulis: ...
   ```
3. **Kode + test.** Test untuk logika bisnis dan setiap bug fix. Jalankan test; laporkan
   hasil yang benar-benar dijalankan.
4. **Dokumentasi inline** (bagian 3) dan dokumentasi modul (`doc-module`) untuk fitur
   yang mengubah perilaku.
5. **Walkthrough.** Ringkas untuk user: entry point, data masuk/keluar, lokasi logika
   bisnis, data yang terpengaruh, perilaku pada input tidak valid.
6. **Commit** satu niat per commit (konvensi proyek; default Conventional Commits:
   `feat(<scope>): ...`, `fix(<scope>): ...`). Jangan commit/push tanpa diminta.

## 2. Debug

1. **Lokalisasi:** pesan error lengkap, langkah reproduksi, kapan mulai muncul.
2. **Reproduksi** dengan test yang gagal bila memungkinkan.
3. **Root cause sebelum solusi.** Jelaskan: penyebab, mengapa perbaikan menutupnya,
   dampak samping.
4. **Perbaiki + test lulus**, lalu catat edge case baru di dokumentasi modul
   (bagian Limitasi) bila relevan.

## 3. Dokumentasi Inline

| Aturan | Contoh |
|---|---|
| Docstring fungsi/kelas publik: tujuan, parameter, nilai balik, error | Format bahasa yang dipakai proyek (Google/NumPy style, JSDoc, KDoc, dll.) |
| Komentar untuk *mengapa*, bukan *apa* | `# Pakai select_related: hanya satu level FK` |
| Keputusan teknis penting | `# KEPUTUSAN TEKNIS: ... ALASAN: ... ALTERNATIF: ...` (ADR bila berdampak luas) |
| Penanda titik kritis | `KONFIGURASI:`, `PERFORMA:`, `TEST MANUAL:`, `TODO(<tiket>):` |
| Pertahankan komentar lama | Perbarui bila perilaku berubah; jangan hapus tanpa alasan |

Bahasa komentar mengikuti konvensi proyek.

## 4. Onboarding ke Codebase

Urutan baca: `AGENTS.md`/`README` → dokumentasi modul → peta routing/entry point →
model data → logika bisnis (service/use case) → lapisan HTTP/UI. Sampaikan ringkasan alur
data sebelum mengubah kode di modul yang belum dikenal.

## 5. Saat Ragu

- Konteks bisnis tidak jelas → tanya, jangan asumsi.
- Dampak ke modul lain tidak pasti → sebutkan risikonya.
- Tidak ada praktik baku → beri 2–3 opsi dengan trade-off.

Proyek dengan orkestrator tiket (mis. RAKIT) memakai skill tool-nya (`tool-rakit`) di atas
alur ini.
