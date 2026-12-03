---
name: arch-adr
description: >-
  Tulis, perbarui status, atau gantikan (supersede) Architecture Decision Record
  (ADR) untuk keputusan teknis yang mahal dibalik, berdampak ke lebih dari satu
  modul atau tim, atau kemungkinan dipertanyakan ulang di kemudian hari: konteks,
  decision drivers, minimal dua opsi nyata dengan pro/kontra, perbandingan,
  keputusan, konsekuensi, dan cara verifikasi. Pakai saat user atau agen minta
  "buat ADR", "catat keputusan arsitektur", "kenapa kita pilih X", "bandingkan
  opsi lalu putuskan", atau mengganti keputusan lama. Bukan untuk dokumen desain
  arsitektur lengkap (pakai arch-design), PRD, atau keputusan kecil yang mudah dibalik.
metadata:
  version: "2.1.0"
  status: active
  domain: arch
  type: process
  phase: design
  roles: "architect, developer"
  tags: "adr, architecture-decision, trade-off, decision-log, madr"
  inputs: "pertanyaan atau judul keputusan; konteks (PRD, NFR, desain, batasan); opsi kandidat bila ada; siapa decider"
  outputs: "docs/decisions/NNNN-<slug>.md, indeks ADR, render HTML, dan handoff"
  next: "dev-ai-assisted-workflow"
  dependencies: "Folder ADR proyek; konteks PRD/desain dari product-prd atau arch-design (opsional)"
  limitations: "Tidak memutuskan atas nama decider; ADR Accepted tidak diedit, hanya di-supersede"
  example: "Buat ADR memilih Redis Streams atau RabbitMQ untuk antrian notifikasi"
  last-reviewed: "2026-12-02"
---

# Architecture Decision Record

Mencatat **satu** keputusan arsitektur: kenapa perlu diputuskan, opsi apa yang
ditimbang, apa yang dipilih, dan apa harganya. ADR adalah ingatan tim: enam bulan
lagi, orang baru (atau agen) harus bisa paham alasannya tanpa bertanya.

## Kapan ADR Diperlukan

Tulis ADR jika keputusan memenuhi minimal satu kriteria:

1. **Mahal dibalik**: mengganti database, pola integrasi, model data inti, vendor.
2. **Berdampak luas**: memengaruhi lebih dari satu modul, service, atau tim.
3. **Akan dipertanyakan**: ada alternatif masuk akal dan alasan pilihannya tidak jelas
   dari kode.
4. **Menukar NFR**: misalnya mengorbankan konsistensi demi performa.

Tidak perlu ADR untuk keputusan lokal yang mudah dibalik atau yang sudah diatur
konvensi project. Jika ragu, tulis versi **Lite**: isi section 1, 3, 5, 6, dan 9, dan
tulis `_N/A (ADR Lite)_` di section lain. Semua heading tetap ada supaya indeks, agen,
dan tool selalu menemukan bagian yang sama.

## Prinsip

- **Minimal dua opsi nyata.** Opsi "pura-pura" yang jelas tidak masuk akal hanya
  membuat ADR terlihat objektif. "Tetap seperti sekarang" adalah opsi sah bila realistis.
- **Pro/kontra terikat ke decision drivers.** Setiap kelebihan dan kekurangan
  merujuk ke driver (NFR, biaya, kemampuan tim, waktu), supaya perbandingannya adil.
- **AI tidak memutuskan atas nama decider.** Agen boleh memberi rekomendasi beserta
  alasannya; keputusan milik orang yang berwenang.
- **ADR Proposed masih draft; ADR Accepted dibekukan.** Selama Proposed, isi boleh diubah.
  Setelah Accepted, keputusan baru ditulis sebagai ADR baru yang menggantikan (supersede)
  ADR lama, supaya riwayat alasan tetap utuh. Perbaikan salah ketik atau tautan rusak
  boleh dilakukan dan dicatat di Status History; perubahan makna wajib lewat supersede.
- **Bukti, bukan opini.** Cantumkan sumber untuk klaim (dokumentasi resmi,
  benchmark, pengalaman insiden).
- **Generik.** Lokasi folder, format nomor, dan decider mengikuti konvensi project.

## Alur Kerja

### 1. Baca konteks

- **Konvensi project** (`AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `README`):
  folder ADR (default `docs/decisions/`; juga umum `docs/adr/`), format nomor,
  siapa decider.
- **ADR yang sudah ada**: nomor terakhir, ADR terkait, ADR yang mungkin digantikan.
- **Sumber kebutuhan**: PRD (FR, NFR, batasan), dokumen desain (`arch-design`),
  insiden atau masalah yang memicu keputusan.

### 2. Rumuskan masalah dan driver

- Tulis masalah sebagai pertanyaan: "Bagaimana kita mengirim notifikasi secara
  andal saat beban puncak?"
- Daftar **decision drivers** dengan ID (`D-1`, `D-2`, ...) dan rujukan ke NFR/FR bila ada.
- Jika masalah atau driver tidak jelas dari konteks, tanyakan dulu (interaktif) atau
  tandai `[ASUMSI]` dan masukkan ke Open Questions (non-interaktif).

### 3. Kumpulkan dan nilai opsi

- Minimal dua opsi realistis. Untuk tiap opsi: deskripsi singkat, pro, kontra,
  perkiraan usaha atau biaya, dan risiko.
- Buat tabel perbandingan driver × opsi (`++`, `+`, `0`, `-`, `--` atau catatan singkat).
- Jika butuh fakta terbaru (versi, harga, batasan layanan), cari dari sumber resmi
  dan cantumkan tautannya.

### 4. Tetapkan keputusan

| Situasi | Status | Isi section Decision |
|---|---|---|
| Decider sudah menyatakan pilihan | `Accepted` | "Dipilih: Opsi X, karena ..." |
| Interaktif, belum ada pilihan | tanyakan dulu | Sajikan rekomendasi dan minta keputusan |
| Non-interaktif, belum ada pilihan | `Proposed` | "Rekomendasi: Opsi X (menunggu keputusan <decider>)" |
| Semua opsi ditolak | `Rejected` | Alasan penolakan, apa langkah berikutnya |

### 5. Tulis konsekuensi dan verifikasi

- **Konsekuensi**: positif, negatif (trade-off yang diterima), risiko + mitigasi,
  dan tindak lanjut (task, ADR lanjutan, perubahan dokumen desain).
- **Confirmation**: bagaimana memastikan keputusan dipatuhi dan masih valid
  (checklist code review, test otomatis atau fitness function, metric, tanggal
  review ulang).
- Diagram kecil bila membantu: blok Mermaid, atau SVG di `docs/decisions/img/`.

### 6. Simpan, beri nomor, render

- **Nomor**: ambil nomor tertinggi di folder ADR + 1, empat digit (`0007`). Jika
  project sudah memakai pola lain (`ADR-007-...`), ikuti pola yang ada.
- **File**: `docs/decisions/<NNNN>-<slug-judul>.md`; judul di dalam dokumen
  `ADR-<NNNN>: <Judul>`.
- **Indeks**: perbarui `docs/decisions/README.md` (buat jika belum ada) dengan tabel
  ID, judul, status, tanggal, dan relasi supersede. Indeks ini yang dibaca orang dan
  agen untuk mengetahui keputusan yang berlaku.
- **Render HTML** dengan skill `doc-html-render` (`--logo-text ADR`) bila tersedia.

### 7. Mengubah status

| Perubahan | Yang diubah |
|---|---|
| Proposed → Accepted | Isi **Decision** jadi "Dipilih: Opsi X, karena <alasan decider>" (pilihan decider boleh berbeda dari rekomendasi), sesuaikan **Consequences** dan **Confirmation** dengan opsi yang dipilih, isi `Date` dan `Deciders`, tambah baris Status History, perbarui indeks. File yang sama, bukan ADR baru |
| Proposed → Rejected | Decision berisi alasan penolakan dan langkah berikutnya; Status History; indeks |
| Accepted → Deprecated | Keputusan tidak berlaku lagi dan tidak ada penggantinya: hanya status, Status History, indeks |
| Accepted → Superseded | Ada keputusan baru yang menggantikan: ikuti langkah 8 |

### 8. Mengganti keputusan lama (supersede)

1. Tulis ADR baru dengan field `Supersedes: ADR-<lama>` dan konteks kenapa keputusan
   lama tidak lagi tepat.
2. Di ADR lama, ubah **hanya** status menjadi `Superseded by ADR-<baru>` dan tambahkan
   satu baris di Status History. Isi lainnya tidak diubah.
3. Perbarui indeks.

### 9. Serah terima

Akhiri balasan dengan path `.md`/`.html`, status, maksimal tiga baris hal yang perlu
diputuskan, dan blok handoff:

```yaml
adr_handoff:
  id: ADR-0007
  path: docs/decisions/0007-<slug>.md
  status: proposed
  decision: "Opsi A"            # atau rekomendasi bila proposed
  supersedes: []
  drivers: [D-1, D-2]
  related: {prd: docs/prd/<slug>.md, nfr: [NFR-01], design: docs/architecture/<slug>.md}
  follow_ups: ["Perbarui data model di arch-design"]
```

## Template

```markdown
# ADR-NNNN: <Judul keputusan, mis. "Gunakan X untuk Y">

| Field | Value |
|---|---|
| Status | Proposed / Accepted / Rejected / Deprecated / Superseded by ADR-NNNN |
| Date | YYYY-MM-DD |
| Deciders | <nama atau peran> |
| Consulted | <pihak yang dimintai pendapat> |
| Supersedes | - |
| Related | PRD: <path> (FR-xx, NFR-xx) · Design: <path> · ADR: <ADR terkait> |

## 1. Context & Problem
<Situasi saat ini, kenapa keputusan dibutuhkan sekarang, dan pertanyaan yang dijawab.>

## 2. Decision Drivers
- **D-1**: <driver> (NFR-xx)
- **D-2**: <driver>

## 3. Considered Options
### Opsi A: <nama>
<Deskripsi singkat.>
- Pro: <terkait D-x>
- Kontra: <terkait D-x>
- Usaha / biaya: <perkiraan>

### Opsi B: <nama>
- Pro:
- Kontra:
- Usaha / biaya:

## 4. Comparison
| Driver | Opsi A | Opsi B |
|---|---|---|
| D-1 | | |

## 5. Decision
**Dipilih: Opsi A**, karena <alasan utama yang merujuk driver>.
<Untuk status Proposed: **Rekomendasi: Opsi A** (menunggu keputusan <decider>).>

## 6. Consequences
### Positive
- 
### Negative / Trade-offs
- 
### Risks & Mitigation
| Risk | Mitigation |
|---|---|
### Follow-ups
- 

## 7. Confirmation
<Cara memastikan keputusan diikuti dan masih valid: checklist review, test atau
fitness function, metric, tanggal review ulang.>

## 8. Open Questions
| ID | Question | Owner | Blocking? |
|---|---|---|---|

## 9. Status History
| Date | Status | Note |
|---|---|---|
| YYYY-MM-DD | Proposed | Draft awal |
```

## Template Indeks (`docs/decisions/README.md`)

```markdown
# Architecture Decision Records

| ID | Judul | Status | Tanggal | Relasi |
|---|---|---|---|---|
| ADR-0001 | ... | Accepted | YYYY-MM-DD | - |
| ADR-0002 | ... | Superseded | YYYY-MM-DD | digantikan ADR-0004 |
```
