# Template dan Aturan Isi Dokumen Blueprint

Heading tetap Bahasa Inggris (agen dan skrip mencarinya); isi mengikuti bahasa user.
Setiap dokumen diawali metadata singkat: `Version`, `Status` (Draft/Reviewed), `Date`,
`Owner`.

## 00 Discovery Brief (`docs/plan/00-discovery.md`)

```
# Discovery Brief
## Problem
## Users and Buyers        (siapa memakai, siapa membayar; bisa berbeda)
## Core Value
## Constraints             (tim, waktu, anggaran, regulasi)
## Anti-goals              (yang sengaja tidak dibangun)
## Assumptions             (tiap asumsi: cara memverifikasi)
```

## 00 Decision Log (`docs/plan/00-decisions.md`)

Tabel: `ID | Tanggal | Keputusan | Alasan | Menggantikan | Dokumen terdampak`.
Revisi user menambah baris baru; baris lama tidak dihapus, ditandai "digantikan D-xx".

## README

`Executive Summary`, `Architecture Overview` (diagram teks atau Mermaid), `Tech Stack`
(tiap pilihan merujuk ADR), `Phased Roadmap` (fase dengan kriteria selesai, bukan
tanggal), `Document Map`, `Open Questions` (satu-satunya tempat daftar asumsi),
`Changelog`.

## 00 Vision and Mission (`docs/plan/00-vision.md`)

`Vision`, `Market Thesis` (klaim pasar bertanda sumber atau asumsi), `Personas`,
`Monetization and Unit Economics` (rentang biaya per pengguna vs pendapatan, dengan
asumsi), `Anti-goals`.

## 01 PRD (`docs/plan/01-prd.md`)

Ringkas; untuk PRD lengkap pakai `product-prd`. Minimal: `Scope` (in/out),
`Functional Requirements` (ID `FR-01`, prioritas MoSCoW), `Non-functional Requirements`
(angka dengan asal), `Edge Cases`.

## 02 User Stories (`docs/plan/02-user-stories.md`)

`Actors`, `Epics`, `Stories` (`US-01` merujuk FR), tiap story dengan acceptance criteria
Given/When/Then yang bisa diuji. Tabel keterlacakan FR ke story.

## 03 ADR (`docs/plan/03-adr.md`)

Satu entri per keputusan kunci: `Context`, `Options` (minimal dua nyata), `Decision`,
`Consequences / Trade-offs`, `Status`. Untuk kedalaman pakai `arch-adr`.

## 04 Wireframe (`docs/plan/04-wireframe.md`)

`Screens` (tujuan, elemen kunci, empat state: empty, loading, error, success),
`Navigation`, `Responsive`, `Interaction and Endpoint Map`. Layanan tanpa UI: tulis
"Tidak berlaku" dan peta endpoint saja.

## 05 Stitch Prompts (`docs/plan/05-stitch-prompts.md` — opsional)

Prompt desain antarmuka terstruktur atau `DESIGN.md` (pakai `design-stitch` bila ada UI).

## 06 Database Design

`Entities` (tabel inti dengan kolom utama), `Relationships` (ERD teks atau Mermaid),
`Indexing Strategy`, `Retention and Deletion` (selaras dengan dokumen legal), `Migration Notes`.

## 07 QA and UAT

`Test Pyramid`, `Test Case Matrix` (fungsional, keamanan, negatif; tiap kasus merujuk
story), `Test Data` (dummy saja), `Release Gate` (kriteria keluar terukur).

## 08 Deployment and CI/CD

`Environments`, `Services and Workers`, `Network and Security`, `Scheduling`,
`Backup and Restore` (termasuk uji pulih), `Monitoring and Alerts`, `Rollback`,
`Cost Estimate` (rentang, asumsi).

## 09 Legal and Compliance

`Data Privacy` (jenis data pribadi, dasar pemrosesan, retensi), `Copyright and Terms`,
`Regulatory Notes`, `Takedown and Audit Procedure`. Catat: ini analisis awal, bukan
nasihat hukum; konfirmasi ke penasihat hukum untuk keputusan berisiko.

## Cek konsistensi (langkah 5)

1. Daftar istilah: ambil nama aktor, modul, dan entitas dari PRD; cari variannya di
   dokumen lain (`grep`) dan seragamkan.
2. Keterlacakan: tiap `FR-xx` Must muncul di minimal satu `US-xx`; tiap `US-xx`
   punya test case di dokumen 07.
3. Keputusan: tiap pilihan stack di README punya ADR; tiap ADR berstatus sama dengan
   Decision Log; tidak ada ADR yang bertentangan dengan keputusan yang lebih baru.
4. Angka: kapasitas, jumlah pengguna, dan biaya di README, NFR, deployment, dan
   unit economics cocok satu sama lain.
5. Data: tiap tabel dengan data pribadi punya aturan retensi dan tercantum di dokumen 09.
6. Sisa: tidak ada `TODO`, `TBD`, `lorem`, atau rahasia; semua asumsi ada di Open Questions.
