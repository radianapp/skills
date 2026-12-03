---
name: tool-rakit-release
description: >-
  Periksa gerbang G3 RAKIT dan siapkan rilis produksi: kelulusan tiket dan
  audit keamanan, kenaikan versi SemVer, CHANGELOG, verifikasi artefak build
  (wheel, image, APK), lalu pengesahan G3 lewat rakit close atas persetujuan
  user. Pakai saat user mengetik /rakit-release, minta "siapkan rilis", "bump
  versi", "tutup tiket G3", atau "cek kesiapan produksi" di proyek RAKIT. Bukan
  untuk deploy server itu sendiri (pakai ops-release dan ops-deploy-vps).
metadata:
  version: "2.1.0"
  status: active
  domain: tool
  type: tool
  phase: release
  roles: "developer, devops, lead-agent"
  tags: "rakit, release, semver, changelog, g3"
  inputs: "versi target (opsional); daftar tiket rilis"
  outputs: "versi naik, CHANGELOG.md, checklist G3, tiket DONE (bila disahkan user)"
  requires: "tool-rakit"
  next: "ops-release"
  dependencies: "rakit-cli (diverifikasi pada 3.3.5): rakit close; file versi proyek; pipeline build; ops-release; sec-baseline; agent-ask-human"
  limitations: "Tidak melakukan deploy. rakit close mengubah status tiket di server dan tidak dapat ditarik dari skill ini; hanya atas persetujuan user."
  example: "Siapkan rilis 1.4.0"
  last-reviewed: "2026-12-03"
---

# RAKIT: Rilis (G3)

> **Pagar rahasia:** jangan membuka, mengutip, mencetak, atau mengirim `.env*`, `*.pem`, `*.key`, token, folder `secrets/`, dan `.rakit/workspace.json` (memuat token API), termasuk saat mencari konteks. Lihat `tool-rakit`.

1. **Tiket**: semua tiket dalam rilis lolos G2 dan UAT. Daftar yang belum = rilis ditahan.
2. **Keamanan**: tidak ada temuan audit terbuka (dependency audit, secret scan; lihat `sec-baseline`).
3. **Versi**: tentukan kenaikan SemVer dari isi rilis (MAJOR: memutus kompatibilitas; MINOR: fitur baru
   kompatibel; PATCH: perbaikan). Versi dari user yang tidak sesuai: tunjukkan perbedaannya dan minta
   konfirmasi. Perbarui semua file versi proyek (mis. `pyproject.toml`, `package.json`, `pubspec.yaml`).
4. **CHANGELOG.md**: entri versi baru dengan bagian Added / Changed / Fixed / Security, merujuk kunci tiket.
5. **Artefak**: build dan verifikasi artefak yang relevan (wheel, image container, APK), termasuk
   checksum bila konvensi proyek memintanya. Rilis bertahap dan rollback: `ops-release`.
6. **Checklist G3** di balasan; nyatakan siap produksi hanya bila semua butir lulus.
7. **Pengesahan di RAKIT (opsional, hanya atas permintaan user)**: `rakit close <KEY> --note "..."`
   mengesahkan G3 di server sampai DONE (butuh token dan URL; tanpa itu kode keluar 2,
   `missing_auth`). `--approve-g2` ikut mengesahkan G2 dan `--pr-url` mencatat tautan PR atau commit;
   keduanya keputusan manusia, jangan dipakai tanpa persetujuan eksplisit user untuk tiket itu. Satu
   perintah per tiket, jangan diulang bila gagal tanpa membaca pesannya.
   Baca hasilnya: `status: closed` (keluar 0) dengan `ticket_status` dan `unlocked_dependents`, atau
   `close_failed` (keluar 1) dengan `server_message`. Setelah DONE, `rakit docs pull` menarik
   dokumentasi gabungan pasca-G3 bila user memintanya.
8. Deploy dilakukan oleh proses atau skill deploy proyek (`ops-deploy-vps`), bukan skill ini.

## Checklist

- [ ] Semua tiket rilis lolos G2 dan UAT; tanpa temuan keamanan terbuka
- [ ] Versi SemVer benar di semua file versi; CHANGELOG diperbarui
- [ ] Artefak terverifikasi
- [ ] `rakit close` hanya dijalankan atas permintaan user; hasilnya dilaporkan apa adanya

## Keluaran akhir (serah terima)

```yaml
rakit_release:
  version: "<x.y.z>"
  gate_g3: "lulus|tertahan: <alasan>"
  changelog: true|false
  artifacts_verified: ["<artefak>"]
  rakit_close: "closed|close_failed|tidak dijalankan"
  unlocked_dependents: ["<KEY>"]
```
