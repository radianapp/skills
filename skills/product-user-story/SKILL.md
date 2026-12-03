---
name: product-user-story
description: >-
  Pecah Functional Requirements (FR) sebuah PRD menjadi Epic dan User Story
  yang lolos INVEST, lengkap dengan acceptance criteria Given/When/Then,
  prioritas MoSCoW, estimasi indikatif, dependensi, dan matriks keterlacakan
  FR ke story. Pakai saat user atau agen orkestrator minta "buat user story",
  "breakdown PRD", "pecah requirement jadi story atau backlog", "tulis
  acceptance criteria", menyiapkan backlog sprint dari PRD, atau menyinkronkan
  story setelah PRD berubah versi. Bukan untuk menulis PRD (pakai product-prd),
  desain teknis atau ADR, maupun task teknis implementasi.
metadata:
  version: "2.1.0"
  status: active
  domain: product
  type: process
  phase: define
  roles: "product-owner, product-manager, business-analyst, qa-engineer"
  tags: "user-story, backlog, acceptance-criteria, invest, epic, traceability"
  inputs: "path PRD Markdown dengan FR ber-ID; opsional Definition of Done dan skala estimasi tim"
  outputs: "dokumen user story Markdown (default docs/user-stories/<slug-prd>.md), render HTML, dan handoff"
  requires: "product-prd"
  next: "arch-design, design-wireframe-spec"
  dependencies: "PRD dengan FR ber-ID (ideal dari product-prd); opsional doc-html-render"
  limitations: "Estimasi story point hanya indikatif; tidak menggantikan refinement tim"
  example: "Pecah PRD docs/prd/cuti.md jadi user story untuk sprint"
  last-reviewed: "2026-12-02"
---

# Product User Story

Mengubah FR di PRD menjadi backlog yang bisa dikerjakan, diuji, dan dilacak
balik ke PRD. Story menjelaskan **kapabilitas yang didapat user**, bukan cara
membangunnya.

## Prinsip

- **Keterlacakan dua arah.** Setiap story menyebut FR (dan Goal) sumbernya, dan
  setiap FR berprioritas Must/Should punya minimal satu story. Story tanpa FR
  adalah tanda scope creep: tandai `Di luar PRD`, jangan ditambahkan diam-diam.
- **Persona diambil dari PRD**, bukan dikarang. Kalau persona yang dibutuhkan
  tidak ada di PRD, catat di Open Questions.
- **Kecil dan bisa diuji.** Acceptance criteria harus bisa dijawab ya/tidak oleh
  orang yang belum pernah ikut diskusi.
- **Tanpa solusi teknis.** "Pakai Redis cache" atau "buat endpoint REST" adalah
  keputusan arsitektur (skill `arch-adr`). Menuliskannya di story mengunci
  keputusan sebelum dievaluasi.
- **Angka di acceptance criteria punya asal.** Angka (batas waktu, jumlah, ambang)
  diambil dari FR, NFR, atau user. Angka yang di PRD bertanda `[ASUMSI]` dibawa
  bersama tandanya. Angka yang belum ada di sumber mana pun tidak dikarang:
  tulis perilakunya dan catat angka yang kurang di Open Questions.
- **Estimasi dari AI hanya indikatif.** Story point adalah ukuran relatif milik
  tim. Tandai sebagai saran sampai tim mengkalibrasinya (refinement atau planning
  poker), supaya angka AI tidak dianggap komitmen.
- **Generik.** Lokasi file, skala estimasi, Definition of Done, format ID, dan
  tool board mengikuti konvensi project.

## Alur Kerja

### 1. Baca konteks

- **Konvensi project** (`AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `README`):
  lokasi dokumen, skala estimasi (Fibonacci, T-shirt), Definition of Done tim,
  batas ukuran story, tool board. Urutan prioritas: permintaan user > konvensi
  project > overlay organisasi > default skill ini.
- **PRD yang ditunjuk**: catat path, versi, dan status. Ambil Goals (G-xx),
  Users & Personas, Scope, Key User Scenarios, FR, NFR, dan Open Questions.
- **Dokumen story yang sudah ada** untuk PRD ini: jika ada, masuk mode
  sinkronisasi (langkah 7), jangan membuat dokumen baru.

### 2. Cek kesiapan PRD

| Kondisi PRD | Tindakan |
|---|---|
| Status Approved | Lanjut |
| Status Draft atau Review | Interaktif: tanyakan dulu apakah tetap lanjut, karena story dari PRD yang belum final berisiko dikerjakan ulang. Non-interaktif: lanjut, beri status dokumen `Provisional`, dan sebutkan di ringkasan |
| FR tanpa ID atau PRD tidak terstruktur | Beri ID sementara (`FR-T01`, ...) di dokumen story dan sarankan PRD diperbarui. Jangan mengubah PRD tanpa diminta |
| Ada Open Question blocking | Story yang terdampak diberi status `Blocked (OQ-xx)` |
| Tidak ada PRD sama sekali | Interaktif: sarankan membuat PRD dulu (`product-prd`), atau lanjut bila user setuju. Non-interaktif atau user memilih lanjut: turunkan FR sementara (`FR-T01`, ...) dari permintaan user, tulis di dokumen story, beri status `Provisional`, dan sebut di ringkasan bahwa belum ada PRD |

### 3. Kelompokkan ke Epic

Epic adalah kelompok kapabilitas besar, biasanya dari Key User Scenarios atau
kumpulan FR yang berkaitan. Format `E-01: <nama>`. Satu FR boleh menghasilkan
beberapa story; satu story sebaiknya berasal dari satu FR (sebutkan semua jika
memang lebih dari satu).

### 4. Tulis story

Gunakan template di bawah. Aturan penulisan:

- **Satu fokus per judul.** Kata "dan" di judul biasanya tanda story harus
  dipecah ("Login dan Register" menjadi dua story).
- **Pecah story yang terlalu besar** (default: lebih dari 3 hari kerja untuk satu
  orang atau lebih dari 8 poin; ikuti batas tim bila ada). Pola pemecahan: per
  langkah alur, per aturan bisnis, per variasi data, happy path dulu lalu edge
  case, atau per peran user.
- **Acceptance criteria Given/When/Then**: minimal satu skenario berhasil dan,
  bila relevan, satu skenario gagal atau edge case. Ganti kata subjektif
  ("mudah", "cepat", "user-friendly") dengan perilaku atau angka yang teramati.
- **NFR**: NFR yang spesifik untuk satu story ditulis sebagai acceptance
  criterion terukur dengan rujukan ID-nya (misalnya `... Then daftar tampil
  dalam < 1 detik (NFR-01)`). NFR lintas fitur masuk ke Definition of Done.
- **Requirement kabur yang belum bisa diestimasi** dijadikan **Spike**: story
  riset berbatas waktu yang menghasilkan keputusan atau temuan. Story turunannya
  diberi estimasi `?` dan catatan "menunggu Spike US-xxx".
- **Prioritas** mengikuti FR sumber. Boleh lebih rendah untuk edge case opsional,
  dengan alasan di Notes.

Kalimat story mengikuti bahasa dokumen: "Sebagai <persona>, saya ingin <aksi>,
sehingga <manfaat>" atau "As a <persona>, I want <action>, so that <benefit>".

### 5. Periksa kualitas (INVEST + checklist)

| Prinsip | Pertanyaan uji |
|---|---|
| **I**ndependent | Bisa dikerjakan tanpa menunggu story lain? Jika tidak, tulis di Dependencies |
| **N**egotiable | Detail masih bisa didiskusikan, bukan spesifikasi kaku? |
| **V**aluable | Manfaatnya untuk user atau bisnis bisa dijelaskan dalam satu kalimat? |
| **E**stimable | Cukup jelas untuk diestimasi? Jika tidak, buat Spike |
| **S**mall | Muat dalam batas ukuran tim? Jika tidak, pecah (kemungkinan itu Epic) |
| **T**estable | Setiap acceptance criterion bisa dijawab ya/tidak? |

- [ ] Setiap FR Must/Should punya minimal satu story di matriks keterlacakan;
      FR Could boleh tanpa story (tulis alasannya); FR Won't tercantum di matriks
      dengan catatan `Won't, tidak dibuat` dan tanpa story
- [ ] Setiap story menyebut FR sumbernya; yang tidak punya diberi tanda `Di luar PRD`
- [ ] Persona berasal dari PRD
- [ ] Tidak ada solusi teknis di story maupun acceptance criteria
- [ ] Angka di acceptance criteria berasal dari FR, NFR, atau user (tanda `[ASUMSI]` ikut dibawa)
- [ ] Estimasi ditandai indikatif; requirement kabur sudah menjadi Spike
- [ ] Dependensi antar story tidak melingkar

### 6. Simpan, render, dan beri versi

- **Path**: konvensi project jika ada; default `docs/user-stories/<slug-prd>.md`,
  memakai slug yang sama dengan file PRD supaya pasangan dokumen mudah ditemukan.
- **Header** mencatat PRD sumber beserta versinya. Itu yang membuat sinkronisasi
  (langkah 7) mungkin dilakukan.
- **Versi**: 0.x selama PRD belum Approved atau story belum di-refine tim; 1.0
  setelah disepakati tim. Kenaikan berikutnya mengikuti aturan PRD (minor untuk
  perubahan kecil, major bila cakupan berubah). Setiap versi menambah satu baris
  Revision History.
- **Render HTML** dengan skill `doc-html-render` (`--logo-text US`) jika tersedia.
  Markdown tetap menjadi sumber kebenaran.
- Tanpa filesystem: kembalikan dokumen lengkap di balasan.

### 7. Sinkronisasi saat PRD berubah

Jika dokumen story sudah ada dan versi PRD lebih baru dari yang tercatat di header:

1. Bandingkan FR lama dan baru: baru, berubah, dihapus, atau pindah ke Out of Scope.
2. FR baru → tambah story. FR berubah → perbarui story dan acceptance criteria,
   tulis di Notes "Diperbarui untuk PRD vX.Y". FR dihapus, keluar cakupan, atau
   prioritasnya turun menjadi Won't → ubah status story menjadi `Dibatalkan`
   dengan alasan di Notes, jangan dihapus. ID story tidak pernah
   dipakai ulang supaya riwayat dan tautan di board tetap valid.
3. Perbarui header PRD sumber, Backlog Summary, Traceability Matrix, dan Revision History.
   Naikkan versi dokumen story: minor bila hanya story yang diperjelas, major bila
   ada story baru atau dibatalkan. Bila status dokumen sebelumnya `Agreed`, kembalikan
   ke `Refined` sampai tim menyepakati perubahannya.
4. Edit dokumen yang sudah ada; jangan membuat file story kedua untuk PRD yang sama.

### 8. Serah terima

Akhiri balasan dengan:

1. Path `.md` dan `.html`, versi, dan status dokumen.
2. Tabel ringkas (ID, judul, Epic, FR, prioritas, estimasi) yang siap disalin ke
   board tim (Jira, Linear, GitHub Projects, atau lainnya).
3. Maksimal tiga baris berisi hal yang perlu diputuskan tim: FR tanpa story,
   Spike, dan Open Question yang memblokir.
4. Blok handoff untuk agen berikutnya:

```yaml
user_story_handoff:
  path: docs/user-stories/<slug>.md
  version: "0.1"
  status: draft
  source_prd: {path: docs/prd/<slug>.md, version: "1.0"}
  epics: [E-01, E-02]
  stories: [US-001, US-002, US-003]
  spikes: [US-004]
  uncovered_frs: []
  blocked: {US-003: OQ-02}
  suggested_next: [arch-design, design-wireframe-spec]
```

## Contoh Singkat

Buruk: "US-007: Notifikasi dan laporan cuti. Sebagai user, saya ingin sistem
cepat dan mudah, pakai WebSocket." Judul berisi dua fokus, persona kabur, tanpa
manfaat, ada solusi teknis, tidak bisa diuji.

Baik: "US-007: Notifikasi pengajuan baru ke atasan. Sebagai atasan langsung,
saya ingin diberi tahu saat ada pengajuan cuti baru, sehingga saya bisa
memutuskan dalam hari yang sama." AC-1: Given karyawan mengirim pengajuan,
When pengajuan tersimpan, Then atasan langsungnya menerima notifikasi berisi
nama, tanggal, dan jenis cuti. AC-2: Given karyawan belum punya atasan di data
master, When pengajuan dikirim, Then pengajuan diteruskan ke HR dan karyawan
melihat pesan bahwa pengajuan sedang dialihkan.

## Template Dokumen

Heading memakai istilah bahasa Inggris yang tetap, supaya agen dan tool bisa
menemukan bagian yang sama di setiap dokumen. Isi ditulis dalam bahasa user
atau project.

```markdown
# User Stories: <Nama Fitur>

| Field | Value |
|---|---|
| Version | 0.1 |
| Status | Draft / Provisional / Refined / Agreed |
| Date | YYYY-MM-DD |
| Source PRD | <path> (v<x.y>, <status>) |
| Author | <dari konteks project atau user> |
| Estimation Scale | Fibonacci 1, 2, 3, 5, 8, 13 (indikatif) |

## Backlog Summary
| ID | Judul | Epic | FR | Prioritas | Estimasi | Status |
|---|---|---|---|---|---|---|
| US-001 | | E-01 | FR-01 | Must | 3 | Draft |

## Traceability Matrix
| FR | Prioritas FR | Story | Catatan |
|---|---|---|---|
| FR-01 | Must | US-001, US-002 | |

## Epic E-01: <Nama Epic>
<Satu kalimat tujuan epic. Goal terkait: G-xx.>

### US-001: <Judul singkat, satu fokus>
**Story**: Sebagai <persona>, saya ingin <aksi>, sehingga <manfaat>.

| Atribut | Nilai |
|---|---|
| Source | FR-01 · G-01 |
| Priority | Must |
| Estimate | 3 (indikatif) |
| Dependencies | - |
| Status | Draft |

**Acceptance Criteria**
- **AC-1** Given <kondisi awal>, When <aksi>, Then <hasil yang teramati>.
- **AC-2** Given <kondisi gagal atau edge case>, When <aksi>, Then <hasil>.

**Notes**: <asumsi, batasan, hal yang tidak termasuk story ini>

## Definition of Done
Berlaku untuk semua story. Ganti dengan DoD tim jika project punya.
- [ ] Semua acceptance criteria lolos pengujian
- [ ] Test otomatis untuk logika baru
- [ ] Code review selesai
- [ ] Dokumentasi terkait diperbarui

## Open Questions
| ID | Pertanyaan | Story terdampak | Pemilik | Blocking? |
|---|---|---|---|---|

## Revision History
| Version | Date | Source PRD | Change |
|---|---|---|---|
| 0.1 | YYYY-MM-DD | v1.0 | Draft awal |
```
