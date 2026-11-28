---
name: product-roadmap
description: >-
  Susun draft pembaruan roadmap produk format Now / Next / Later / Parked dari
  PRD, user story, ADR, dan jejak git, lalu tampilkan perbedaannya dengan
  roadmap yang berlaku beserta alasan setiap perpindahan. Pakai saat user atau
  agen minta "update roadmap", "review roadmap bulanan", "susun prioritas
  fitur", "apa yang sedang dan akan dikerjakan", atau setelah PRD baru
  disetujui. Hanya menghasilkan usulan (ROADMAP.draft.md); keputusan prioritas
  tetap milik pemilik produk. Bukan untuk menulis PRD, user story, atau jadwal
  Gantt bertanggal.
metadata:
  version: "2.1.0"
  status: active
  domain: product
  type: process
  phase: define
  roles: "product-manager, product-owner"
  tags: "roadmap, prioritization, now-next-later, planning, portfolio"
  inputs: "folder PRD; dokumen user story; indeks ADR; ROADMAP.md yang berlaku; git log (opsional)"
  outputs: "ROADMAP.draft.md, render HTML, ringkasan perubahan, dan handoff"
  requires: "product-prd"
  next: "product-prd, product-user-story"
  dependencies: "Folder PRD; ROADMAP.md lama (opsional); git log (opsional)"
  limitations: "Hanya draft usulan; tidak menimpa ROADMAP.md; tanpa tanggal pasti"
  example: "Review roadmap bulan ini dari PRD yang ada"
  last-reviewed: "2026-11-28"
---

# Product Roadmap

Merangkum **ke mana produk bergerak** dalam format Now / Next / Later / Parked,
berbasis outcome, bukan tanggal pasti. Skill ini menyiapkan usulan yang mudah
disetujui atau ditolak per baris; prioritas adalah keputusan bisnis manusia.

## Prinsip

- **Hanya draft.** Jangan pernah menimpa `ROADMAP.md`. Tulis `ROADMAP.draft.md` dan
  tunjukkan perbedaannya. Roadmap adalah komitmen ke stakeholder; perubahan harus
  disetujui pemilik produk.
- **Setiap perpindahan punya alasan.** Item yang pindah kategori ditandai dan diberi
  alasan satu kalimat, supaya peninjau bisa menyetujui per item tanpa membaca ulang semuanya.
- **Outcome, bukan fitur.** Setiap baris menyebut goal/outcome dan merujuk PRD-nya.
- **Tanpa tanggal pasti.** Format Now/Next/Later menghindari janji tanggal yang mudah
  meleset; jika organisasi butuh tanggal, cantumkan sebagai target kuartal di Notes.
- **Progres adalah perkiraan.** Ditandai dengan sumber buktinya (status PRD, status story,
  commit, rilis), bukan klaim pasti.

## Alur Kerja

### 1. Kumpulkan bahan

- **Konvensi project**: lokasi roadmap (default `ROADMAP.md` di root, arsip di
  `docs/roadmap/`), lokasi PRD, board yang dipakai.
- **PRD**: semua file di folder PRD (default `docs/prd/`, abaikan subfolder user story).
  Catat nama fitur, status, versi, goal utama.
- **User story dan ADR**: status story (berapa yang Done), ADR yang masih Proposed
  (sering jadi blocker).
- **Git (opsional)**: commit atau branch yang menyebut slug fitur sejak roadmap terakhir.
- **ROADMAP.md yang berlaku** sebagai pembanding.

Jika bahan banyak dan tool mendukung sub-agent atau konteks terpisah, kerjakan di sana
agar percakapan utama tetap ringkas.

### 2. Klasifikasikan

| Kategori | Kriteria |
|---|---|
| Now | Sedang dikerjakan (PRD Approved dan ada story/commit aktif), **atau diusulkan mulai** di periode ini: PRD Approved dan ada slot Now |
| Next | 1–2 rilis berikutnya: PRD Approved atau Review, belum mulai |
| Later | Ide tervalidasi, belum prioritas: PRD Draft atau catatan discovery |
| Parked | Sengaja ditunda; wajib ada alasan |

Aturan menjaga fokus:

- Batasi item Now (default maksimal 3, atau sesuai kapasitas tim di konvensi project).
- Pindahkan Next → Now hanya jika item Now sebelumnya sudah rilis atau dipindah ke
  Parked secara sadar.
- Bila slot Now kosong atau di bawah batas setelah review, **usulkan** item Next dengan
  PRD Approved untuk masuk Now (tandai "mulai periode ini") daripada membiarkan Now
  kosong. Keputusan akhir tetap di user; draft hanya usulan.
- Jika Later lebih panjang dari Now + Next, usulkan triase (gabung, parkir, atau buang).
- Item tanpa PRD boleh masuk Later, tetapi tandai "belum ada PRD".

### 3. Tulis draft dan perbedaannya

Tulis `ROADMAP.draft.md` dengan template di bawah. Bagian **Proposed Changes** memuat
setiap item yang baru, pindah, atau dihapus, beserta alasannya. Render HTML dengan
`doc-html-render` (`--logo-text MAP`) bila tersedia.

### 4. Setelah disetujui

Jika user menyetujui (seluruhnya atau sebagian): salin versi lama ke
`docs/roadmap/ROADMAP-YYYY-MM-DD.md`, terapkan perubahan yang disetujui ke
`ROADMAP.md`, dan hapus atau kosongkan draft. Jangan menerapkan item yang ditolak.

### 5. Serah terima

```yaml
roadmap_handoff:
  draft: ROADMAP.draft.md
  now: [cuti-online]
  next: [pengingat-invoice]
  moved: [{item: laporan-hr, from: next, to: later, reason: "menunggu ADR-0003"}]
  missing_prd: [notifikasi-wa]
  decisions_needed: ["Setujui perpindahan laporan-hr ke Later?"]
```

## Template

```markdown
# Roadmap: <Nama Produk>

| Field | Value |
|---|---|
| Version | <YYYY-MM-DD> |
| Status | Draft |
| Based on | ROADMAP.md (<tanggal versi berlaku>) |

## 1. Now
| Theme / Epic | Outcome | PRD | Progress | Notes |
|---|---|---|---|---|

## 2. Next
| Theme / Epic | Outcome | PRD | Notes |
|---|---|---|---|

## 3. Later
| Theme / Epic | Outcome | Notes |
|---|---|---|

## 4. Parked
| Theme / Epic | Alasan ditunda | Tinjau ulang |
|---|---|---|

## 5. Proposed Changes
| Item | Dari | Ke | Alasan |
|---|---|---|---|

## 6. Risks & Dependencies
<Blocker lintas item: ADR yang belum diputuskan, dependensi tim lain, kapasitas.>
```
