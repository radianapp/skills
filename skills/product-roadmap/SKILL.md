---
name: product-roadmap
description: >-
  Susun draft pembaruan roadmap produk format Now / Next / Later / Parked dari
  PRD, user story, ADR, dan jejak git, lalu tampilkan perbedaannya dengan
  roadmap yang berlaku beserta alasan setiap perpindahan. Pakai saat user atau
  agen minta "update roadmap", "review roadmap bulanan", "susun prioritas
  fitur", "apa yang sedang dan akan dikerjakan", atau setelah PRD baru
  disetujui. Menghasilkan usulan (ROADMAP.draft.md) dan baru menerapkannya ke
  ROADMAP.md setelah pemilik produk menyetujui per item; keputusan prioritas
  tetap milik pemilik produk. Bukan untuk menulis PRD, user story, atau jadwal
  Gantt bertanggal.
metadata:
  version: "2.2.0"
  status: active
  domain: product
  type: process
  phase: define
  roles: "product-manager, product-owner"
  tags: "roadmap, prioritization, now-next-later, planning, portfolio"
  inputs: "folder PRD; dokumen user story; indeks ADR; ROADMAP.md yang berlaku; git log (opsional)"
  outputs: "ROADMAP.draft.md, render HTML, ringkasan perubahan, dan handoff"
  next: "product-prd, product-user-story"
  dependencies: "Folder PRD; ROADMAP.md lama (opsional); git log (opsional)"
  limitations: "ROADMAP.md hanya diubah setelah persetujuan eksplisit; tanpa tanggal pasti; progres berupa perkiraan dari bukti"
  example: "Review roadmap bulan ini dari PRD yang ada"
  last-reviewed: "2026-12-02"
---

# Product Roadmap

Merangkum **ke mana produk bergerak** dalam format Now / Next / Later / Parked,
berbasis outcome, bukan tanggal pasti. Skill ini menyiapkan usulan yang mudah
disetujui atau ditolak per baris; prioritas adalah keputusan bisnis manusia.

## Prinsip

- **Draft dulu.** Jangan menimpa `ROADMAP.md` tanpa persetujuan. Tulis `ROADMAP.draft.md` dan
  tunjukkan perbedaannya; terapkan hanya yang disetujui (langkah 4). Roadmap adalah komitmen ke stakeholder; perubahan harus
  disetujui pemilik produk.
- **Setiap perpindahan punya alasan.** Item yang pindah kategori ditandai dan diberi
  alasan satu kalimat, supaya peninjau bisa menyetujui per item tanpa membaca ulang semuanya.
- **Outcome, bukan fitur.** Setiap baris menyebut goal/outcome dan merujuk PRD-nya.
- **Tanpa tanggal pasti.** Format Now/Next/Later menghindari janji tanggal yang mudah
  meleset; jika organisasi butuh tanggal, cantumkan sebagai target kuartal di Notes.
- **Urutan berdasar bukti, bukan skor karangan.** Di dalam tiap kategori, urutkan menurut
  goal yang didukung, dependensi, dan kesiapan PRD. Pakai metode skor (RICE, WSJF, dll.)
  hanya bila project sudah memakainya dan datanya ada; angka yang belum ada ditandai
  `[ASUMSI]`, sama seperti di PRD.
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
- **ROADMAP.md yang berlaku** sebagai pembanding. Bila belum ada, ini roadmap pertama:
  semua item masuk Proposed Changes dengan `Dari` = `(baru)`, dan header `Based on` diisi
  `belum ada roadmap`. Tetap tulis draft; `ROADMAP.md` baru dibuat setelah disetujui (langkah 4).

Jika bahan banyak dan tool mendukung sub-agent atau konteks terpisah, kerjakan di sana
agar percakapan utama tetap ringkas.

### 2. Klasifikasikan

| Kategori | Kriteria |
|---|---|
| Now | Sedang dikerjakan (PRD Approved dan ada story/commit aktif), **atau diusulkan mulai** di periode ini: PRD Approved dan ada slot Now |
| Next | 1–2 rilis berikutnya: PRD Approved atau Review, belum mulai |
| Later | Ide tervalidasi, belum prioritas: PRD Draft atau catatan discovery |
| Parked | Sengaja ditunda; wajib ada alasan |
| Selesai | Sudah rilis: keluar dari roadmap, dicatat di Proposed Changes dengan `Ke` = `Selesai` dan bukti rilisnya |

PRD berstatus Superseded tidak dipetakan sendiri; ikuti PRD penggantinya. FR atau
fitur yang di PRD berprioritas Won't tidak masuk roadmap versi ini.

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

Hanya dengan persetujuan eksplisit user (seluruhnya atau per item):

1. Salin `ROADMAP.md` yang berlaku ke `docs/roadmap/ROADMAP-YYYY-MM-DD.md` (tanggal hari
   ini) sebelum mengubah apa pun. Roadmap pertama tidak punya versi lama untuk diarsipkan.
2. Terapkan **hanya** perubahan yang disetujui ke `ROADMAP.md`. Item yang ditolak tetap di
   posisi lamanya (atau tidak ditambahkan bila item baru).
3. Perbarui header: `Version` = tanggal hari ini, `Status` = `Berlaku`, dan tambah baris
   `Approved by` berisi nama atau peran yang menyetujui.
4. Hapus atau kosongkan `ROADMAP.draft.md`.
5. Laporkan di balasan: perubahan yang diterapkan, yang ditolak, dan path arsip.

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
