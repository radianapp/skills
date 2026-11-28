---
name: qa-uat-release
description: >-
  Susun rencana pengujian dan UAT: struktur test (unit, integrasi, E2E),
  checklist UAT dari acceptance criteria yang dijalankan sebagai pengguna,
  skenario negatif, data uji dummy, serta laporan hasil UAT sebelum rilis.
  Pakai saat fitur siap diuji, mendekati rilis, atau saat user meminta test
  plan, checklist UAT, atau skenario E2E. Bukan untuk versi dan changelog
  (pakai ops-release); untuk proyek RAKIT pakai tool-rakit-uat.
metadata:
  version: "1.0.0"
  status: active
  domain: qa
  type: process
  phase: verify
  roles: "qa-engineer, developer, product-manager"
  tags: "uat, test-plan, e2e, acceptance-testing, qa"
  inputs: "user story + acceptance criteria; build di staging"
  outputs: "docs/uat/<versi-atau-fitur>.md (rencana + hasil), skenario E2E opsional"
  requires: "product-user-story"
  next: "ops-release"
  dependencies: "Lingkungan staging; runner E2E (opsional, mis. Playwright)"
  limitations: "Tidak menggantikan pengujian oleh pengguna nyata; tidak memakai data produksi"
  example: "Buat checklist UAT untuk rilis 1.3"
  last-reviewed: "2026-11-28"
---

# Test Plan dan UAT

## 1. Struktur Test

| Lapisan | Isi | Lokasi default |
|---|---|---|
| Unit | Satu fungsi/kelas, cepat, tanpa I/O | `tests/unit/` |
| Integrasi | Antar-komponen (DB, antrean, layanan) | `tests/integration/` |
| E2E | Alur pengguna nyata di browser/perangkat | `tests/e2e/` |

Ikuti struktur proyek bila sudah ada.

## 2. Rencana UAT

1. **Dari acceptance criteria:** setiap AC menjadi minimal satu skenario: langkah, data
   uji, hasil yang diharapkan, kolom Lulus/Gagal, catatan.
2. **Skenario negatif:** input salah atau aneh, pengguna tanpa izin, sesi habis, koneksi
   lambat, perangkat mobile sungguhan bila relevan.
3. **Data uji dummy** yang jelas palsu; jangan pakai data produksi atau data pribadi asli.
4. Simpan di `docs/uat/<versi-atau-fitur>.md` dengan tabel skenario dan kolom penguji +
   tanggal. Render HTML dengan `doc-html-render` bila proyek memakai output HTML.

```markdown
| ID | AC | Langkah | Data uji | Hasil diharapkan | Hasil | Catatan |
|---|---|---|---|---|---|---|
| UAT-01 | AC1 | Login → isi form → Kirim | Karyawan Uji A | Tersimpan, status Menunggu | | |
```

## 3. Menjalankan UAT

- Uji **sebagai pengguna**, bukan developer: jangan memakai DevTools atau akses DB untuk
  "membantu" lolos.
- Catat bukti (screenshot, rekaman E2E) untuk skenario yang gagal.
- Otomatiskan skenario stabil sebagai E2E dengan selector berbasis role/label/test-id.

## 4. Laporan

Ringkas: jumlah skenario lulus/gagal, temuan beserta tingkat keparahan, skenario yang
belum dijalankan dan alasannya, rekomendasi (lanjut rilis / perbaiki dulu). Jangan
melaporkan lulus untuk skenario yang tidak dijalankan.
