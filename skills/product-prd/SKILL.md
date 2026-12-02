---
name: product-prd
description: >-
  Susun atau revisi Product Requirements Document (PRD) untuk produk, project,
  atau fitur besar: problem statement, goals dan non-goals, success metric
  SMART, persona, scope, functional dan non-functional requirements, risiko,
  dan open questions. Pakai saat user atau agen orkestrator minta "buat PRD",
  "product spec", "dokumen requirement", "dokumen kebutuhan produk", atau ingin
  menetapkan apa yang dibangun dan kenapa sebelum desain atau arsitektur
  dimulai, termasuk memperbarui atau menaikkan versi PRD yang sudah ada. Bukan
  untuk desain teknis (ADR/arsitektur), user story, atau tugas coding biasa.
metadata:
  version: "2.2.0"
  status: active
  domain: product
  type: process
  phase: define
  roles: "product-manager, product-owner, business-analyst"
  tags: "prd, requirements, scope, success-metrics, product-spec"
  inputs: "ide produk atau fitur; bukti masalah (interview, data, tiket); target user; batasan"
  outputs: "file PRD Markdown (default docs/prd/<slug>.md), render HTML, dan handoff"
  next: "product-user-story, arch-design"
  dependencies: "Tidak ada; opsional doc-html-render untuk HTML"
  limitations: "Tidak memutuskan solusi teknis; metric butuh data baseline dari user; tidak menyetujui PRD sendiri"
  example: "Buatkan PRD fitur pengingat jatuh tempo invoice, 38% invoice telat bayar"
  last-reviewed: "2026-12-02"
---

# Product PRD

Menghasilkan PRD yang menjawab **kenapa** dan **apa**, bukan **bagaimana**. PRD
adalah kontrak yang menjadi rujukan user story, arsitektur, desain, dan QA, jadi
kejelasan dan keterlacakan lebih penting daripada panjang dokumen.

## Prinsip

- **Masalah dulu, solusi belakangan.** Background dan Goals menjelaskan masalah
  dan hasil yang diinginkan. Pilihan teknologi adalah urusan arsitektur (ADR).
  PRD yang menyebut framework, database, atau vendor di Goals mengunci keputusan
  sebelum alternatifnya dievaluasi.
- **Goal tanpa metric hanyalah harapan.** Jika goal tidak bisa dinyatakan sebagai
  metric, pertajam goal-nya. Jika data baseline atau target belum ada, catat di
  Open Questions, jangan dikarang: target karangan terlihat meyakinkan dan nantinya
  diperlakukan sebagai komitmen.
- **Setiap angka punya asal.** Angka di PRD (baseline, target, ambang guardrail,
  target metric leading, NFR) berasal dari user atau data yang dirujuk. Angka usulan
  boleh ditulis supaya diskusi lebih cepat, tetapi **setiap** angka usulan ditandai
  `[ASUMSI]` di sel yang sama dan dirujuk dari satu Open Question yang memblokir,
  misalnya "OQ-xx: Apakah target M-01..M-04 disepakati?". Satu angka usulan tanpa
  tanda sudah cukup membuat seluruh tabel terbaca sebagai komitmen.
- **Non-goals mencegah scope creep.** Bagian ini paling sering dilewati padahal
  paling banyak menghemat pekerjaan ulang.
- **ID yang bisa dilacak.** Setiap FR merujuk ke goal (G-xx), setiap goal punya
  metric (M-xx). User story dan test case nantinya merujuk ID ini.
- **Tidak terikat project.** Nama, pemilik, path, bahasa, dan konvensi diambil
  dari project dan user. Tidak ada organisasi, orang, atau stack tertentu yang
  ditanam di skill ini.

## Alur Kerja

### 1. Baca konteks project

Sebelum menulis, cari:

- **Konvensi project**: `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `README`,
  atau indeks dokumentasi. Isinya bisa menentukan lokasi PRD, penamaan file,
  bahasa dokumen, atau approver. Urutan prioritas bila bertentangan: permintaan
  user saat ini > konvensi project > overlay organisasi (jika ada) > default skill ini.
- **PRD yang sudah ada** di folder PRD (default `docs/prd/`). Jika fitur ini sudah
  punya PRD, revisi dokumen itu (langkah 6), jangan membuat file baru.
- **Bahan discovery** yang disebut user: catatan interview, riset, tiket, analitik.

### 2. Cek kesiapan

Background yang bermakna butuh empat hal:

1. masalahnya (apa yang salah atau belum ada),
2. siapa yang mengalaminya,
3. bukti seberapa sering atau seberapa parah (kutipan, data, jumlah tiket),
4. hasil seperti apa yang dianggap berhasil.

- **Interaktif** (ada orang di percakapan): jika poin 1 atau 2 belum ada, tanyakan
  dulu sebelum menulis, dalam satu pesan berisi maksimal ~5 pertanyaan terfokus.
  Kekurangan poin 3 atau 4 boleh masuk Open Questions.
- **Non-interaktif** (dipanggil agen lain, terjadwal, batch): jangan berhenti.
  Tulis draft, tandai setiap pernyataan hasil dugaan dengan `[ASUMSI]`, cantumkan
  semuanya di Open Questions, dan biarkan status Draft. Orkestrator yang memutuskan
  apakah pertanyaan itu diteruskan ke manusia.

Jangan pernah menyajikan masalah yang diasumsikan seolah sudah terkonfirmasi.

### 3. Pilih kedalaman

- **Full** (default): produk baru, fitur besar, banyak stakeholder, atau ada aspek
  kepatuhan dan privasi data.
- **Lite**: eksperimen, spike, prototipe yang kemungkinan dibuang. Isi section 1,
  2, 3, 5, 12, 13 dan tulis `_N/A (PRD Lite)_` di section lainnya. Semua heading
  tetap ada supaya dokumen bisa berkembang menjadi Full tanpa dirombak, dan tool
  yang membaca PRD selalu menemukan section yang sama.

Jika tidak jelas mana yang berlaku, tanyakan (interaktif) atau pilih Full dan sebutkan.

### 4. Tulis dengan template

Pakai template di bawah. Nomor dan judul section dibuat tetap supaya reviewer,
agen, dan script selalu menemukan bagian yang sama: boleh menambah sub-section di
dalam sebuah section, tetapi jangan mengganti nama, mengubah urutan, atau menghapus
section.

Untuk panduan dan contoh baik/buruk per section, baca `references/section-guide.md`
bila tersedia.

Heading template memakai istilah bahasa Inggris yang tetap; isi ditulis dalam
bahasa user atau project, dengan istilah baku (PRD, SLA, MoSCoW, p95) tetap
bahasa Inggris.

### 5. Periksa sebelum menyimpan

- [ ] Background dan Goals bebas dari pilihan teknologi, vendor, atau implementasi
- [ ] Setiap goal punya minimal satu metric dengan baseline, target, timeframe, dan
      sumber data, atau Open Question yang menjelaskan data apa yang kurang
- [ ] Setiap angka yang bukan dari user atau data (termasuk target metric leading
      dan ambang guardrail) bertanda `[ASUMSI]` dan dirujuk dari Open Question
- [ ] Ada minimal satu Non-Goal
- [ ] Setiap FR punya ID, prioritas MoSCoW, dan rujukan goal (baris `Won't` boleh
      memakai `-`)
- [ ] Setiap item In Scope terpetakan ke minimal satu FR
- [ ] NFR terukur sebisa mungkin ("p95 < 500 ms", bukan "cepat")
- [ ] Setiap `[ASUMSI]` juga tercantum di Open Questions
- [ ] Tidak ada teks placeholder template yang tertinggal
- [ ] Status sesuai kenyataan: tidak pernah "Approved" kecuali ada orang yang menyetujui

### 6. Simpan, render, dan beri versi

**Path**: konvensi project jika ada; jika tidak, `docs/prd/<slug>.md` dengan slug
berupa nama fitur dalam kebab-case. Satu file per PRD: versi dicatat di dalam
dokumen dan riwayatnya ada di Revision History serta version control. Salinan
dengan versi di nama file akan saling berbeda dan membingungkan mana yang berlaku.
Jika project sudah memakai nama file berversi, ikuti project.

| Perubahan | Kenaikan versi | Contoh |
|---|---|---|
| Draft baru | mulai | 0.1 |
| Edit selama Draft atau Review | minor | 0.1 → 0.2 |
| Disetujui | ke 1.0 | 0.4 → 1.0 |
| Klarifikasi setelah disetujui, cakupan tetap | minor | 1.0 → 1.1 |
| Goals, scope, atau metric berubah setelah disetujui | major, status kembali Review | 1.1 → 2.0 |

Tambahkan satu baris Revision History untuk setiap versi baru.

**Render HTML** dengan skill `doc-html-render` (`--logo-text PRD`) bila tersedia,
sehingga ada `docs/prd/<slug>.html` di samping file Markdown. Markdown tetap menjadi
sumber kebenaran. Jika tidak ada filesystem, kembalikan dokumen lengkap di balasan.

**Gerbang status**: Draft → Review jika tidak ada Open Question yang memblokir dan
pemeriksaan langkah 5 lolos. Review → Approved hanya dengan konfirmasi eksplisit
dari orang (atau approver yang tertulis di dokumen).

### 7. Serah terima

Akhiri balasan dengan:

1. Path `.md` dan `.html`, versi, dan status.
2. Maksimal tiga baris: apa yang harus diputuskan sebelum status bisa naik ke Approved.
3. Blok handoff yang bisa dibaca orkestrator dan skill berikutnya:

```yaml
prd_handoff:
  path: docs/prd/<slug>.md
  html: docs/prd/<slug>.html
  version: "0.1"
  status: draft
  depth: full
  goals: [G-01, G-02]
  functional_requirements: [FR-01, FR-02, FR-03]
  blocking_questions: [OQ-01]
  suggested_next: [product-user-story]
```

## Template

```markdown
# PRD: <Nama Produk atau Fitur>

| Field | Value |
|---|---|
| Version | 0.1 |
| Status | Draft / Review / Approved / Superseded |
| Depth | Full / Lite |
| Date | YYYY-MM-DD |
| Author | <dari konteks project atau user> |
| Approver(s) | <nama atau peran, atau TBD> |
| Related | <catatan discovery, tiket, ADR, desain> |

## 1. Background & Problem
<Apa yang terjadi sekarang, siapa yang terdampak, seberapa sering dan seberapa parah.
Bukti: kutipan, data, tiket. Tanpa solusi.>

## 2. Goals & Non-Goals
### Goals
- **G-01**: <hasil yang terukur>
### Non-Goals
- <hasil yang sengaja tidak dikejar di versi ini, dan alasannya>

## 3. Success Metrics
| ID | Metric | Goal | Baseline | Target | Timeframe | Data source |
|---|---|---|---|---|---|---|
| M-01 | | G-01 | | | | |

**Guardrails** (tidak boleh memburuk): <metric dan ambang batas>

## 4. Users & Personas
<User utama dan sekunder, konteks, dan job-to-be-done mereka.
Rujuk persona hasil discovery bila ada.>

## 5. Scope
### In Scope
- 
### Out of Scope (this version)
- <deliverable yang ditunda, beserta target versinya bila diketahui>

## 6. Key User Scenarios
1. Sebagai <persona>, saat <situasi>, saya <aksi> sehingga <hasil>.

## 7. Functional Requirements
| ID | Requirement | Priority | Goal | Notes |
|---|---|---|---|---|
| FR-01 | Sistem harus ... | Must | G-01 | |

Prioritas memakai MoSCoW: Must / Should / Could / Won't. Baris Won't boleh berisi
`-` di kolom Goal. User story dan acceptance criteria dibuat kemudian dan merujuk ID ini.

## 8. Non-Functional Requirements
| ID | Category | Requirement (terukur) |
|---|---|---|
| NFR-01 | Performance | |

Pertimbangkan: performance, availability, security & privacy, compliance,
accessibility, scalability, observability & analytics, localization.

## 9. Assumptions & Constraints
- **Asumsi**: ...
- **Batasan**: <anggaran, tenggat, regulasi, platform, kapasitas tim>

## 10. Dependencies
<Tim, sistem, vendor, atau keputusan yang menjadi ketergantungan, dan apa yang bergantung pada fitur ini.>

## 11. Risks
| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|

## 12. Open Questions
| ID | Question | Owner | Needed by | Blocking? |
|---|---|---|---|---|
| OQ-01 | | | | Yes / No |

## 13. Revision History
| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | YYYY-MM-DD | | Draft awal |
```
