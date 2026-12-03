---
name: qa-uat-release
description: >-
  Susun rencana pengujian dan UAT: struktur test (unit, integrasi, E2E),
  checklist UAT dari acceptance criteria yang dijalankan sebagai pengguna,
  skenario negatif, data uji dummy, pencatatan hasil dari penguji dengan tingkat
  keparahan, kriteria keluar, retest, serta laporan siap/tidak rilis.
  Pakai saat fitur siap diuji, mendekati rilis, atau saat user meminta test
  plan, checklist UAT, atau skenario E2E. Bukan untuk versi dan changelog
  (pakai ops-release); untuk proyek RAKIT pakai tool-rakit-uat.
metadata:
  version: "1.1.0"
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
  last-reviewed: "2026-12-02"
---

# Test Plan dan UAT

**Peran AI.** Agent menyusun rencana, data uji, dan skenario E2E, menjalankan skenario
otomatis bila runner tersedia, serta mencatat hasil dari penguji. UAT manual dijalankan
oleh pengguna atau perwakilannya; agent tidak menandai skenario manual sebagai lulus atas
inisiatif sendiri.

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
4. Simpan di `docs/uat/<versi-atau-fitur>.md`. Header mencatat **build yang diuji**
   (versi + commit), lingkungan, dan periode, supaya hasil UAT terikat ke build tertentu.
   Render HTML dengan `doc-html-render` (`--logo-text UAT`) bila proyek memakai output HTML.

```markdown
| Field | Value |
|---|---|
| Build | v1.3.0-rc.1 (commit a1b2c3d) |
| Lingkungan | staging |
| Status | Rencana / Berjalan / Selesai |

| ID | AC | Langkah | Data uji | Hasil diharapkan | Hasil | Keparahan | Penguji | Tanggal | Catatan |
|---|---|---|---|---|---|---|---|---|---|
| UAT-01 | AC1 | Login → isi form → Kirim | Karyawan Uji A | Tersimpan, status Menunggu | | | | | |
```

## 3. Menjalankan UAT

- Uji **sebagai pengguna**, bukan developer: jangan memakai DevTools atau akses DB untuk
  "membantu" lolos.
- Catat bukti (screenshot, rekaman E2E) untuk skenario yang gagal.
- Otomatiskan skenario stabil sebagai E2E dengan selector berbasis role/label/test-id.

## 4. Mencatat Hasil

Hasil dari penguji dicatat di dokumen yang sama, lengkap dengan penguji dan tanggal.

| Hasil | Arti |
|---|---|
| Lulus | Hasil sesuai harapan |
| Gagal | Tidak sesuai; wajib keparahan dan catatan (bukti: screenshot, rekaman, langkah reproduksi) |
| Belum dijalankan | Tidak dicoba, dengan alasan. **Tidak dihitung lulus** (setara "Tidak diverifikasi" di `qa-quality-gate`) |
| N/A | Tidak berlaku untuk build ini, dengan alasan |

| Keparahan | Contoh |
|---|---|
| Kritis | Kebocoran data, akses tanpa izin, kehilangan data, alur utama tidak bisa dipakai |
| Tinggi | Fitur utama salah hasil, tanpa jalan memutar |
| Sedang | Ada jalan memutar, atau fitur sekunder salah |
| Rendah | Kosmetik, teks, tata letak |

## 5. Kriteria Keluar dan Retest

Rilis **boleh jalan** hanya bila:

- semua skenario dari acceptance criteria Lulus (atau N/A dengan alasan),
- tidak ada temuan Kritis atau Tinggi yang masih terbuka,
- temuan Sedang yang dibiarkan sudah disetujui pemilik produk dan tercatat,
- tidak ada skenario AC yang Belum dijalankan.

Setelah perbaikan: jalankan ulang skenario yang gagal **pada build baru** (catat build-nya),
plus skenario terkait yang mungkin terdampak, sebagai putaran baru di dokumen yang sama
(mis. kolom atau tabel "Putaran 2"). Hasil putaran lama tidak dihapus.

## 6. Laporan

Ringkas: build yang diuji, jumlah Lulus / Gagal / Belum dijalankan, temuan per keparahan,
keputusan (**siap rilis** / **belum siap**) beserta alasan dari kriteria keluar, dan rencana
retest. Jangan melaporkan lulus untuk skenario yang tidak dijalankan. Sign-off rilis
dicatat dengan nama pemberi persetujuan dan tanggal.

Proyek RAKIT memakai `tool-rakit-uat` (flow E2E di runner RAKIT) dengan format dokumen
dan aturan hasil yang sama.
