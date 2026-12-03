---
name: ops-release
description: >-
  Tutup pekerjaan menjadi rilis yang tercatat: tentukan kenaikan versi SemVer
  dari isi perubahan, perbarui file versi, tulis CHANGELOG (Keep a Changelog)
  dan catatan rilis, sinkronkan dokumentasi terdampak, dan siapkan tag. Pakai
  saat fitur/perbaikan selesai dan akan dirilis, saat user meminta "naikkan
  versi", "update changelog", "buat release notes", atau "siapkan rilis".
  Tidak melakukan deploy (pakai skill deploy proyek, mis. ops-deploy-vps) dan
  tidak push/tag tanpa persetujuan.
metadata:
  version: "1.1.0"
  status: active
  domain: ops
  type: process
  phase: release
  roles: "developer, devops, lead-agent"
  tags: "semver, changelog, release-notes, versioning, tag"
  inputs: "daftar perubahan sejak rilis terakhir (commit, PR, tiket)"
  outputs: "versi baru di file versi, CHANGELOG.md, catatan rilis, usulan tag"
  requires: "qa-quality-gate"
  next: "ops-deploy-vps"
  dependencies: "Git"
  limitations: "Tidak deploy; tidak membuat tag/push tanpa persetujuan user"
  example: "Siapkan rilis untuk fitur export CSV"
  last-reviewed: "2026-12-02"
---

# Rilis: Versi, Changelog, Catatan Rilis

## 0. Syarat Sebelum Rilis

| Syarat | Bukti |
|---|---|
| Definition of Done lulus untuk semua perubahan | Laporan `qa-quality-gate` |
| UAT **siap rilis** untuk perubahan yang terlihat pengguna | Laporan `qa-uat-release` dengan sign-off |
| Tidak ada temuan keamanan Kritis/Tinggi terbuka; audit dependensi bersih | `sec-baseline`, `pip-audit`/`npm audit` |
| Migrasi kompatibel ke belakang dan rencana rollback ada | `ops-deploy-vps` (bagian Rollback) |

Syarat yang belum terpenuhi ditulis di ringkasan; rilis ditahan sampai dipenuhi atau
pemilik produk memutuskan lain secara eksplisit. Proyek RAKIT memakai gerbang G3
(`tool-rakit-release`).

## 1. Kumpulkan Perubahan

Sumber, dari yang paling dipercaya:

1. Bagian `## [Unreleased]` di `CHANGELOG.md` bila proyek mengisinya selama development.
2. Commit/PR/tiket sejak tag terakhir: `git log $(git describe --tags --abbrev=0)..HEAD --oneline`.
3. Bila tidak ada akses git dan tidak ada `[Unreleased]`, minta daftar perubahan ke user;
   jangan menebak isi rilis.

Bila keduanya ada, cocokkan: commit yang belum tercatat di `[Unreleased]` disebut di ringkasan.
Kelompokkan: Added, Changed, Deprecated, Removed, Fixed, Security.

## 2. Tentukan Versi (SemVer `MAJOR.MINOR.PATCH`)

| Kenaikan | Bila |
|---|---|
| MAJOR | Perubahan yang memutus kompatibilitas: API publik, skema data tanpa migrasi kompatibel, perilaku yang diandalkan pengguna |
| MINOR | Fitur baru yang kompatibel |
| PATCH | Perbaikan bug, optimasi internal, pembaruan dependensi tanpa perubahan perilaku |

Kenaikan ditentukan oleh perubahan **paling besar** dalam rilis: satu perubahan yang memutus
kompatibilitas menjadikan rilis MAJOR walaupun sisanya fitur kecil.

| Petunjuk | Kenaikan |
|---|---|
| Conventional Commits `feat!:` / footer `BREAKING CHANGE:` / changelog bertanda BREAKING | MAJOR |
| `feat:` | MINOR |
| `fix:`, `perf:`, `deps:` tanpa perubahan perilaku | PATCH |
| `docs:`, `test:`, `chore:`, `refactor:` saja | Tidak perlu rilis, atau PATCH bila tetap dirilis |

- **Pra-1.0.0**: perubahan besar boleh di MINOR, tetapi sebutkan.
- **Pre-release** untuk UAT/staging: `1.3.0-rc.1`, `1.3.0-rc.2`, lalu `1.3.0` untuk rilis final
  (pakai titik, `-rc.1`, agar nomor dibandingkan sebagai angka; dengan `-rc1`, `-rc10` diurutkan
  sebelum `-rc2`). Hasil UAT mencatat versi pre-release yang diuji.
- **Hotfix** untuk rilis yang sudah jalan: cabang dari tag rilis (`git switch -c hotfix/1.3.1 v1.3.0`),
  perbaikan minimal, rilis PATCH, lalu gabungkan kembali ke cabang utama.
- Jika user meminta versi yang tidak sesuai aturan, tunjukkan perbedaannya dan minta konfirmasi.

## 3. Perbarui File

1. **Semua** file versi proyek (mis. `pyproject.toml`, `package.json` termasuk di subfolder
   frontend, `pubspec.yaml`, `VERSION`, konstanta `__version__`). Cari dengan pencarian versi
   lama di repo; semua harus sama setelah diubah.
2. `CHANGELOG.md` format [Keep a Changelog](https://keepachangelog.com/):
   ```markdown
   ## [1.3.0] - YYYY-MM-DD
   ### Added
   - Export CSV daftar cuti untuk HR (#123)
   ### Fixed
   - Zona waktu tanggal cuti (#118)
   ```
   Pindahkan isi bagian `[Unreleased]` ke versi baru dan biarkan `[Unreleased]` kosong.
   Perubahan yang memutus kompatibilitas ditandai **BREAKING** di awal butir. Judul versi
   memakai format `## [x.y.z] - YYYY-MM-DD` (dibaca tool, mis. preflight `skill`).
3. Catatan rilis untuk pengguna (bahasa non-teknis) bila proyek memakainya, mis.
   `docs/releases/v1.3.0.md`.
4. Dokumentasi terdampak: dokumen modul, API, `.env.example` (nama variabel baru).
5. **Rilis MAJOR**: catatan upgrade/migrasi untuk pengguna atau klien API: apa yang berubah,
   contoh sebelum/sesudah, langkah menyesuaikan, dan sampai kapan versi lama didukung bila ada.

## 4. Verifikasi dan Tag

- Build/test lulus pada versi baru; syarat di bagian 0 terpenuhi.
- Commit perubahan versi + changelog sebagai satu commit (`chore(release): v1.3.0`), hanya
  bila user meminta commit.
- Usulkan perintah tag, jalankan hanya setelah user setuju:
  `git tag -a v1.3.0 -m "v1.3.0"` lalu `git push origin v1.3.0`.
- Deploy memakai tag ini (mis. `scripts/deploy.sh v1.3.0` di `ops-deploy-vps`); skill ini
  tidak melakukan deploy.

## 5. Ringkasan

```markdown
- Versi: 1.2.3 → 1.3.0 (MINOR: fitur baru kompatibel)
- File diubah: pyproject.toml, CHANGELOG.md, docs/releases/v1.3.0.md
- Syarat rilis: DoD lulus, UAT siap rilis (docs/uat/rilis-1.3.md), audit bersih
- Menunggu persetujuan: tag v1.3.0 dan push
```
