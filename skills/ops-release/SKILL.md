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
  version: "1.0.0"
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
  last-reviewed: "2026-11-28"
---

# Rilis: Versi, Changelog, Catatan Rilis

## 1. Kumpulkan Perubahan

Baca commit/PR/tiket sejak tag terakhir (`git log <tag-terakhir>..HEAD --oneline`).
Kelompokkan: Added, Changed, Deprecated, Removed, Fixed, Security.

## 2. Tentukan Versi (SemVer `MAJOR.MINOR.PATCH`)

| Kenaikan | Bila |
|---|---|
| MAJOR | Perubahan yang memutus kompatibilitas: API publik, skema data tanpa migrasi kompatibel, perilaku yang diandalkan pengguna |
| MINOR | Fitur baru yang kompatibel |
| PATCH | Perbaikan bug, optimasi internal, pembaruan dependensi tanpa perubahan perilaku |

Pra-1.0.0: perubahan besar boleh di MINOR, tetapi sebutkan. Jika user meminta versi yang
tidak sesuai aturan, tunjukkan perbedaannya dan minta konfirmasi.

## 3. Perbarui File

1. File versi proyek (mis. `pyproject.toml`, `package.json`, `pubspec.yaml`, `VERSION`).
2. `CHANGELOG.md` format [Keep a Changelog](https://keepachangelog.com/):
   ```markdown
   ## [1.3.0] - YYYY-MM-DD
   ### Added
   - Export CSV daftar cuti untuk HR (#123)
   ### Fixed
   - Zona waktu tanggal cuti (#118)
   ```
   Pindahkan isi bagian `[Unreleased]` bila ada.
3. Catatan rilis untuk pengguna (bahasa non-teknis) bila proyek memakainya, mis.
   `docs/releases/v1.3.0.md`.
4. Dokumentasi terdampak: dokumen modul, API, `.env.example` (nama variabel baru),
   panduan migrasi bila MAJOR.

## 4. Verifikasi dan Tag

- Build/test lulus pada versi baru; gerbang mutu lulus (`qa-quality-gate`).
- Usulkan perintah tag, jalankan hanya setelah user setuju:
  `git tag -a v1.3.0 -m "v1.3.0"` lalu `git push origin v1.3.0`.

## 5. Ringkasan

```markdown
- Versi: 1.2.3 → 1.3.0 (MINOR: fitur baru kompatibel)
- File diubah: pyproject.toml, CHANGELOG.md, docs/releases/v1.3.0.md
- Menunggu persetujuan: tag v1.3.0 dan push
```
