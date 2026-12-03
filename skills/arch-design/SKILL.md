---
name: arch-design
description: >-
  Susun dokumen desain arsitektur untuk fitur atau sistem sebelum development:
  diagram C4 (Context, Container, Component bila perlu), model data dan ERD,
  integrasi dan ringkasan kontrak API, pemetaan NFR ke solusi, aspek lintas
  fungsi (security, observability, deployment, migrasi), serta daftar keputusan
  yang perlu ADR. Pakai saat user atau agen minta "desain arsitektur",
  "architecture design", "C4 diagram", "ERD", "rancang integrasi", atau setelah
  PRD dan user story siap dan fitur menyentuh struktur data baru, integrasi
  eksternal, atau keputusan teknis besar. Bukan untuk mencatat satu keputusan
  (pakai arch-adr), dokumentasi API detail (doc-api), atau menulis kode.
metadata:
  version: "1.2.0"
  status: active
  domain: arch
  type: process
  phase: design
  roles: "architect, developer"
  tags: "architecture, c4, erd, data-model, api-contract, integration, nfr"
  inputs: "PRD (FR, NFR, batasan); user story; dokumen arsitektur yang ada; konvensi stack project"
  outputs: "docs/architecture/<slug>.md, diagram, render HTML, daftar kandidat ADR, dan handoff"
  requires: "product-prd"
  next: "arch-adr, doc-api"
  dependencies: "PRD (wajib); user story dari product-user-story (opsional); konvensi stack proyek; Mermaid CLI untuk diagram HTML (opsional)"
  limitations: "Tidak menulis kode; keputusan besar dirujuk ke ADR; detail OpenAPI di skill lain"
  example: "Buat desain arsitektur aplikasi cuti dari PRD yang sudah approved"
  last-reviewed: "2026-12-02"
---

# Architecture Design

Menerjemahkan **apa** (PRD dan user story) menjadi **bagaimana** pada tingkat
sistem: komponen apa yang terlibat, data apa yang disimpan, bagaimana komponen
berbicara, dan bagaimana NFR dipenuhi. Detailnya secukupnya untuk mulai membangun
dengan aman, tidak lebih.

## Prinsip

- **Detail sebanding risiko.** Context selalu; Container bila ada lebih dari satu unit
  deploy atau sistem eksternal; Component hanya untuk modul yang kompleks atau
  berisiko tinggi; level Code tidak perlu (kode adalah sumbernya).
- **Netral teknologi di skill, spesifik di project.** Skill ini tidak menentukan stack.
  Pilihan teknologi mengikuti konvensi project dan skill pengetahuan (`stack-*`);
  pilihan baru yang signifikan dicatat sebagai ADR.
- **Keputusan besar tidak dikubur di dokumen desain.** Keputusan yang memenuhi kriteria
  ADR ditulis lewat skill `arch-adr`; dokumen desain cukup merujuk ID-nya.
- **Terlacak ke kebutuhan.** Setiap elemen penting menyebut FR/NFR yang dilayaninya,
  dan setiap NFR punya mekanisme serta cara verifikasi.
- **Angka punya asal.** Angka kapasitas, beban, atau target (request per detik, ukuran
  data, uptime) diambil dari NFR atau user. Perkiraan sendiri boleh, asal ditandai
  `[ASUMSI]` dan dicatat di Open Questions, sama seperti di PRD.
- **Diagram sebagai kode.** Mermaid di Markdown agar mudah di-diff; ilustrasi untuk
  pembaca non-teknis boleh SVG animasi (lihat skill `doc-html-render`).

## Alur Kerja

### 1. Baca konteks

- **Konvensi project**: lokasi dokumen (default `docs/architecture/`), stack, pola
  arsitektur yang dipakai, standar keamanan, model data bersama.
- **PRD dan user story**: FR, NFR, batasan, persona, Open Questions.
- **Arsitektur yang sudah ada**: dokumen desain lain, data model bersama
  (default `docs/architecture/data-model.md`), indeks ADR. Desain baru harus konsisten
  dengan keputusan yang berlaku, atau secara eksplisit mengusulkan perubahan lewat ADR.
- **Dokumen desain yang sudah ada** untuk fitur ini (`docs/architecture/<slug>.md`):
  revisi dokumen itu (lihat langkah 9), jangan membuat dokumen kedua.

| Kondisi | Tindakan |
|---|---|
| PRD Approved | Lanjut. User story membantu, tetapi tidak wajib |
| PRD Draft atau Review | Interaktif: tanyakan dulu. Non-interaktif: lanjut dengan status `Provisional` |
| Tidak ada PRD | Interaktif: sarankan `product-prd` dulu, atau lanjut bila user setuju. Non-interaktif atau user memilih lanjut: tulis kebutuhan yang diturunkan dari permintaan sebagai `[ASUMSI]`, status `Provisional` |
| ADR baru Accepted sejak dokumen terakhir | Revisi dokumen agar sesuai ADR (langkah 9) |

### 2. Tentukan cakupan dan tingkat detail

Tulis ringkasan solusi 3–5 kalimat dan tentukan level C4 yang dibutuhkan beserta
alasannya. Bagian yang tidak relevan diisi `_N/A: <alasan>_`, jangan dihapus.

### 3. Gambar Context dan Container

- **Context**: sistem sebagai satu kotak, aktor (persona PRD), dan sistem eksternal.
- **Container**: aplikasi web, API, worker, database, cache, storage, antrian, dan
  sistem eksternal, dengan protokol di setiap panah.
- Gunakan Mermaid `graph LR`/`flowchart`; beri label singkat dan konsisten dengan
  nama di bagian lain dokumen.

### 4. Model data

- Entitas, atribut kunci, relasi, kepemilikan (modul mana yang menulis), siklus hidup.
- Tandai data pribadi/sensitif (`PII`) dan aturan retensinya.
- Mermaid `erDiagram` untuk entitas baru atau yang berubah. Perbarui juga data model
  bersama project bila ada.
- Untuk setiap entitas baru, tetapkan: tipe primary key, foreign key beserta perilaku
  hapus (`cascade`, `restrict`, `set null`), constraint unik, dan indeks (termasuk indeks
  komposit untuk pola query utama).
- Terapkan pola standar bila relevan dengan konvensi project: kolom audit
  (`created_at`, `updated_at`, pembuat), soft delete, dan isolasi data multi-tenant
  (kolom/tenant scope di setiap query).
- Rencanakan migrasi tanpa downtime untuk tabel yang sudah berisi data: pola
  expand → migrate → contract, backfill bertahap, dan langkah rollback.

### 5. Integrasi dan kontrak API

- Daftar antarmuka internal dan eksternal: arah, gaya (REST, event, webhook, batch),
  autentikasi, dan FR yang dilayani.
- Ringkas kontrak di tabel (method, path atau topik, auth, tujuan). Spesifikasi detail
  (mis. OpenAPI) mengikuti konvensi project dan dibantu skill `doc-api`; untuk project
  API-first, kontrak dibuat sebelum implementasi.
- Untuk integrasi eksternal: batas rate, timeout, retry, idempotensi, dan apa yang
  terjadi saat layanan eksternal mati.

### 6. Petakan NFR

Setiap NFR dari PRD mendapat baris: mekanisme atau taktik, komponen yang
menanganinya, dan cara verifikasi (test beban, monitoring, audit). NFR tanpa
mekanisme adalah risiko dan masuk ke section Risks.

### 7. Aspek lintas fungsi

Security (autentikasi, otorisasi, perlindungan data), observability (log, metric,
trace, alert), penanganan error, deployment, migrasi data, dan rencana rollback.
Tulis secukupnya; tandai `N/A` dengan alasan bila tidak relevan. Untuk security, rujuk
baseline keamanan project atau skill `sec-baseline` bila tersedia.

### 8. Keputusan dan risiko

- Tabel keputusan: yang sudah ada ADR-nya (rujuk ID), dan **kandidat ADR** yang
  memenuhi kriteria `arch-adr`. Tawarkan untuk membuat ADR-nya, atau buat langsung
  bila diminta.
- Risiko teknis dan Open Questions dengan pemilik.

### 9. Periksa, simpan, render

- [ ] Level C4 sesuai risiko dan alasannya tertulis
- [ ] Setiap container dan integrasi punya protokol dan arah
- [ ] Entitas baru punya relasi, pemilik, dan penandaan PII
- [ ] Setiap NFR punya mekanisme dan cara verifikasi
- [ ] Keputusan besar dirujuk ke ADR atau masuk daftar kandidat ADR
- [ ] Tidak ada kode implementasi; hanya kontrak dan struktur

Simpan ke `docs/architecture/<slug>.md` (slug sama dengan PRD), render HTML dengan
`doc-html-render` (`--logo-text ARCH`). Versi mengikuti aturan PRD (0.x Draft,
1.0 Approved).

**Merevisi dokumen yang sudah ada** (PRD berubah, ADR baru Accepted, atau temuan saat
implementasi):

1. Edit file yang sama. Perbarui semua bagian yang terdampak, bukan hanya satu tabel:
   diagram, integrasi, NFR mapping, Decisions, dan Risks.
2. Kandidat ADR yang sudah diputuskan pindah ke status Accepted dengan ID-nya; tambahkan
   ID itu di `Related ADRs`.
3. Naikkan versi: minor untuk klarifikasi; major bila struktur berubah (container,
   integrasi, atau model data baru). Dokumen yang tadinya Approved kembali ke `Review`
   sampai disetujui lagi, kecuali user menyebut siapa yang menyetujui.
4. Tambah satu baris Revision History yang menyebut pemicunya (mis. "Sesuaikan dengan ADR-0003").
5. Jangan menyimpang dari ADR Accepted secara diam-diam. Bila desain perlu berbeda,
   tulis kandidat ADR baru yang akan menggantikannya.

### 10. Serah terima

```yaml
design_handoff:
  path: docs/architecture/<slug>.md
  version: "0.1"
  status: draft
  source_prd: {path: docs/prd/<slug>.md, version: "1.0"}
  c4_levels: [context, container]
  entities: [LeaveRequest, LeaveBalance]
  interfaces: [notification-email, hr-master-data]
  adr_existing: [ADR-0003]
  adr_candidates: ["Mekanisme pengiriman notifikasi"]
  open_questions: [OQ-01]
  suggested_next: [arch-adr, doc-api]
```

## Template

````markdown
# Architecture Design: <Nama Fitur atau Sistem>

| Field | Value |
|---|---|
| Version | 0.1 |
| Status | Draft / Provisional / Review / Approved |
| Date | YYYY-MM-DD |
| Author | <dari konteks project atau user> |
| Source PRD | <path> (v<x.y>) |
| Related ADRs | <ADR-NNNN, ...> |

## 1. Overview
<Ringkasan solusi 3–5 kalimat, cakupan, dan level C4 yang dipakai beserta alasannya.>

## 2. Context Diagram
```mermaid
graph LR
  user([Persona]) --> sys[Sistem]
  sys --> ext[(Sistem Eksternal)]
```

## 3. Container Diagram
<Diagram Mermaid dan tabel: Container | Tanggung jawab | Teknologi (sesuai konvensi project) | FR/NFR.>

## 4. Component Diagram
<Hanya untuk modul kompleks; selain itu `_N/A: <alasan>_`.>

## 5. Data Model
<Mermaid erDiagram dan tabel: Entitas | Pemilik | PII | Retensi | Catatan.>

## 6. Integrations & API Contracts
| Interface | Arah | Gaya | Auth | Tujuan | FR |
|---|---|---|---|---|---|

## 7. NFR Mapping
| NFR | Mekanisme | Komponen | Verifikasi |
|---|---|---|---|

## 8. Cross-Cutting Concerns
### Security
### Observability
### Error Handling
### Deployment, Migration & Rollback

## 9. Decisions
| Keputusan | Status | ADR |
|---|---|---|
| | Kandidat ADR / Accepted | ADR-NNNN |

## 10. Risks & Open Questions
| ID | Risiko / Pertanyaan | Pemilik | Mitigasi / Needed by |
|---|---|---|---|

## 11. Revision History
| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | YYYY-MM-DD | | Draft awal |
````
