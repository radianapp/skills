---
name: ops-ci-cd
description: >-
  Rancang dan tinjau pipeline CI/CD (misalnya GitHub Actions atau GitLab CI):
  tahap lint, tes, build, pemindaian dependensi dan rahasia, artefak, caching,
  matriks versi, deploy bergerbang persetujuan, izin paling sempit (least
  privilege), versi action dan image yang dipin, rahasia hanya lewat secret
  store dan tidak pernah dicetak ke log, aman terhadap pull request dari fork
  (hindari pull_request_target dengan checkout kode PR), rollback, dan
  notifikasi. Pakai saat membuat atau mengubah workflow CI, pipeline lambat atau
  flaky, "otomatiskan tes dan deploy", atau mereview file workflow. Bukan untuk
  langkah deploy ke VPS itu sendiri (ops-deploy-vps) atau definisi gerbang
  kualitas (qa-quality-gate).
metadata:
  version: "1.0.0"
  status: active
  domain: ops
  type: process
  phase: release
  roles: "devops, developer, security-engineer"
  tags: "ci-cd, github-actions, pipeline, secrets, least-privilege, deployment"
  inputs: "repo dengan perintah tes dan build; target deploy; workflow yang ada (bila ada)"
  outputs: "berkas workflow CI/CD, ringkasan keputusan (tahap, gerbang, izin, rahasia), daftar risiko yang tersisa"
  requires: ""
  next: "ops-deploy-vps, ops-release, qa-quality-gate"
  dependencies: "platform CI (GitHub Actions, GitLab CI, atau setara); secret store platform"
  limitations: "Tidak menjalankan pipeline sungguhan dan tidak mengelola secret di platform; user yang mengisi secret. Contoh YAML mengikuti GitHub Actions dan perlu disesuaikan bila platform lain. Belum diuji bersama agen sungguhan; tetap draft sampai evals lulus."
  example: "Buatkan workflow CI untuk proyek Django ini: lint, tes, build image"
  last-reviewed: "2026-12-11"
---

# Pipeline CI/CD

Pipeline adalah kode yang berjalan dengan kredensial tim. Salah konfigurasi di sini membocorkan
rahasia atau menjalankan kode orang asing dengan hak penuh. Karena itu keamanan pipeline dirancang
bersamaan dengan kecepatannya.

## Prinsip

- **Rahasia hanya dari secret store.** Tidak ada nilai rahasia di berkas workflow, `echo`, atau log.
  Bila perlu menguji akses, cek keberadaan tanpa mencetak nilai.
- **Izin paling sempit.** Setel `permissions` di level workflow ke `contents: read`, naikkan per job
  hanya bila perlu.
- **Kode tak tepercaya tidak berjalan dengan rahasia.** Pull request dari fork tidak boleh mendapat
  rahasia. Hindari `pull_request_target` yang melakukan checkout kode PR; bila terpaksa, jangan
  jalankan kode dari PR di dalamnya.
- **Pin versi.** Action dipin ke commit SHA (atau tag versi mayor yang tepercaya dengan keputusan sadar),
  image dan dependensi dipin ke versi atau digest.
- **Input dari luar adalah data.** Judul PR, nama branch, dan isi isu tidak disisipkan langsung ke
  perintah shell (`${{ github.event.* }}` di `run:`); lewatkan lewat variabel lingkungan.
- **Deploy lewat gerbang.** Produksi hanya dari branch utama atau tag, dengan persetujuan manual
  untuk lingkungan produksi dan rencana rollback.

## Langkah

### 1. Inventaris

Perintah install, lint, tes, build; versi runtime; layanan yang dibutuhkan tes (database); target deploy;
secret yang diperlukan (nama saja); siapa yang boleh menyetujui produksi.

### 2. Rancang tahap

1. **Lint dan format** (cepat, gagal lebih dulu)
2. **Tes** (dengan layanan pendukung, matriks versi bila perlu)
3. **Keamanan**: audit dependensi, pemindaian rahasia
4. **Build** artefak atau image (tanpa rahasia di dalam image)
5. **Deploy staging** otomatis dari branch utama
6. **Deploy produksi** dengan persetujuan, dari tag

Tahap paralel bila tidak bergantung; pakai `needs` untuk urutan; batalkan run lama dengan `concurrency`.

### 3. Tulis workflow

Mulai dari kerangka:

```yaml
name: ci
on:
  pull_request:
  push:
    branches: [main]
permissions:
  contents: read
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@<commit-sha>
      - uses: actions/setup-python@<commit-sha>
        with:
          python-version: "3.12"
          cache: pip
      - run: pip install -r requirements.txt
      - run: pytest
```

Ganti `<commit-sha>` dengan SHA yang diverifikasi dari repo action resmi; jangan mengarang SHA.
Setiap job diberi `timeout-minutes`.

### 4. Cache dan kecepatan

Cache dependensi berdasarkan hash berkas kunci; jangan cache hasil yang membawa rahasia.
Pisahkan tes cepat dan lambat; flaky test dikarantina dengan tiket, bukan diulang otomatis tanpa batas.

### 5. Tinjau workflow yang ada

Periksa dan laporkan: rahasia tercetak atau diekspor ke log; `pull_request_target` dengan checkout
kode PR; `permissions` terlalu luas atau tidak diset; action tanpa pin; interpolasi `${{ }}` dari
input luar di `run:`; deploy tanpa gerbang; token berumur panjang yang bisa diganti OIDC.

### 6. Rollback dan notifikasi

Deploy menyimpan versi sebelumnya; rollback adalah satu perintah atau satu run terdokumentasi
(lihat `ops-runbook`). Notifikasi kegagalan ke kanal tim tanpa membocorkan log berisi rahasia.

## Checklist

- [ ] Rahasia hanya dari secret store; tidak dicetak atau di-echo
- [ ] `permissions` paling sempit; `timeout-minutes` di tiap job
- [ ] Tidak ada `pull_request_target` yang menjalankan kode PR dengan rahasia
- [ ] Action dan image dipin; input luar tidak disisipkan ke shell
- [ ] Tahap: lint, tes, keamanan, build, deploy bergerbang
- [ ] Produksi dengan persetujuan manual dan rencana rollback
- [ ] Hal yang tidak bisa diverifikasi (SHA, secret terpasang) dilaporkan

## Keluaran akhir (serah terima)

```yaml
cicd_result:
  workflow_files: []
  stages: []
  secrets_required: []
  risks_found: []
  production_gate: manual|none
  unverified: []
```
