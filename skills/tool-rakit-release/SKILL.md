---
name: tool-rakit-release
description: >-
  Periksa gerbang G3 RAKIT dan siapkan rilis produksi: kelulusan tiket dan
  audit keamanan, kenaikan versi SemVer, CHANGELOG, dan verifikasi artefak
  build (wheel, image, APK). Pakai saat user mengetik /rakit-release,
  minta "siapkan rilis", "bump versi", atau "cek kesiapan produksi" di proyek
  RAKIT. Bukan untuk deploy server itu sendiri.
metadata:
  version: "2.0.1"
  status: active
  domain: tool
  type: tool
  phase: release
  roles: "developer, devops, lead-agent"
  tags: "rakit, release, semver, changelog, g3"
  inputs: "versi target (opsional); daftar tiket rilis"
  outputs: "versi naik, CHANGELOG.md, checklist G3"
  requires: "tool-rakit"
  dependencies: "RAKIT; file versi proyek; pipeline build"
  limitations: "Tidak melakukan deploy"
  example: "Siapkan rilis 1.4.0"
  last-reviewed: "2026-11-28"
---

# RAKIT: Rilis (G3)

> **Pagar rahasia:** jangan membuka, mengutip, atau mengirim `.env*`, `*.pem`, `*.key`,
> token, atau folder `secrets/`, termasuk saat mencari konteks. Lihat `tool-rakit`.

1. **Tiket**: semua tiket dalam rilis lolos G2 dan UAT. Daftar yang belum = rilis ditahan.
2. **Keamanan**: tidak ada temuan audit keamanan terbuka (dependency audit, secret scan).
3. **Versi**: tentukan kenaikan SemVer dari isi rilis (MAJOR: perubahan yang memutus
   kompatibilitas; MINOR: fitur baru kompatibel; PATCH: perbaikan). Jika user memberi
   versi yang tidak sesuai aturan ini, tunjukkan perbedaannya dan minta konfirmasi.
   Perbarui semua file versi proyek (mis. `pyproject.toml`, `package.json`, `pubspec.yaml`).
4. **CHANGELOG.md**: entri versi baru dengan bagian Added / Changed / Fixed / Security,
   merujuk kunci tiket.
5. **Artefak**: build dan verifikasi artefak yang relevan (wheel, image container, APK),
   termasuk checksum bila konvensi proyek memintanya.
6. **Checklist G3** di balasan; nyatakan siap produksi hanya bila semua butir lulus.
   Deploy dilakukan oleh proses/skill deploy proyek, bukan skill ini.
