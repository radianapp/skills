---
name: design-wireframe-spec
description: >-
  Susun spesifikasi wireframe dan prototipe layar (teks terstruktur, bukan
  gambar) untuk screen atau alur baru: tujuan layar, elemen kunci berurutan
  prioritas visual, empat state wajib (empty, loading, error, success),
  interaksi, responsif, aksesibilitas, dan pemetaan ke komponen design system
  project; opsional mockup HTML statis atau sketsa SVG. Pakai saat user atau
  agen minta "wireframe", "spesifikasi layar", "prototipe UI", "mockup", "desain
  screen", atau sebelum coding layar yang kompleks atau berisiko membingungkan.
  Bukan untuk desain visual final, design system baru, atau implementasi kode.
metadata:
  version: "2.2.0"
  status: active
  domain: design
  type: process
  phase: design
  roles: "designer, product-owner, developer"
  tags: "wireframe, prototype, ui-spec, ux, screen-states, mockup"
  inputs: "nama screen atau alur; user story terkait; design system dan stack UI project"
  outputs: "docs/wireframe/<screen>.md, render HTML, opsional <screen>.mockup.html, dan handoff"
  requires: "product-user-story"
  next: "arch-design, dev-ai-assisted-workflow, tool-figcraft"
  dependencies: "User story; design system proyek di AGENTS.md; opsional doc-html-render"
  limitations: "Spesifikasi teks + mockup statis, bukan desain visual final"
  example: "Buatkan wireframe spec layar form pengajuan cuti"
  last-reviewed: "2026-11-28"
---

# Wireframe & Prototype Spec

Menjelaskan **apa yang ada di layar dan bagaimana layar berperilaku** sebelum kode
ditulis. Spesifikasi teks lebih mudah ditinjau, di-diff, dan dibaca agen daripada
gambar; mockup hanya dibuat bila mempercepat keputusan.

## Kapan Dipakai

| Situasi | Tindakan |
|---|---|
| Layar atau alur baru yang kompleks (onboarding, dashboard utama, pembayaran, wizard) | Wajib spec |
| Layar yang sering membingungkan user atau punya banyak state | Wajib spec |
| CRUD standar (list, detail, form sederhana) memakai komponen design system | Cukup deskripsi di user story; spec opsional |

## Prinsip

- **Satu tujuan utama per layar.** Jika ada dua tugas utama, mungkin itu dua layar.
- **Urut prioritas visual**, bukan urutan acak: apa yang harus dilihat user pertama.
- **Empat state wajib**: empty, loading, error, success. Ini bagian yang paling sering
  terlewat dan menjadi sumber bug UX.
- **Pakai design system project.** Komponen, warna, dan spacing merujuk token atau
  komponen yang sudah ada (mis. Dasa UI, PicoCSS, Material 3) sesuai konvensi project.
  Tidak ada warna hex atau CSS inline di spesifikasi maupun mockup.
- **Terlacak.** Setiap elemen penting merujuk user story / acceptance criteria.

## Alur Kerja

### 1. Baca konteks

- **Konvensi project**: lokasi (default `docs/wireframe/`), design system dan stack UI
  (web server-rendered, SPA, mobile), panduan aksesibilitas.
- **User story** yang ditunjuk: persona, acceptance criteria, NFR (performa, aksesibilitas).
- Jika user story belum ada, tanyakan dulu (interaktif) atau tulis spec dengan tanda
  `Provisional` dan daftar asumsi (non-interaktif).

### 2. Tulis spesifikasi

Gunakan template di bawah. Untuk setiap elemen: komponen design system yang dipakai,
data yang ditampilkan, aksi, dan rujukan AC. Untuk interaksi: pemicu, perilaku, dan
umpan balik (termasuk partial update bila stack memakainya).

### 3. Sketsa atau mockup (opsional)

| Kebutuhan | Bentuk | Lokasi |
|---|---|---|
| Struktur layout kasar | Sketsa SVG low-fidelity (kotak + label) | `docs/wireframe/img/<screen>.svg` |
| Layar web dengan stack HTML | Mockup HTML statis memakai komponen design system asli | `docs/wireframe/<screen>.mockup.html` |
| Mobile | Daftar widget/komponen per area layar + sketsa SVG | `docs/wireframe/img/<screen>.svg` |

Mockup memakai nama `.mockup.html` agar tidak bertabrakan dengan HTML hasil render
dokumen spec. Sketsa SVG mengikuti aturan ilustrasi di skill `doc-html-render`.
Bila layar perlu digambar di aplikasi desain (mis. FigCraft), pakai `tool-figcraft`: spesifikasi
tetap sumber kebenaran dan gambar hanya turunannya, dicatat di bagian "Jembatan desain".
Tanpa alat desain, `skill wireframe docs/wireframe/<layar>.md` membuat HTML low-fi satu berkas (satu frame per state) langsung dari tabel Key Elements dan States; pakai ini untuk tinjauan cepat, bukan sebagai desain akhir.

### 4. Periksa

- [ ] Tujuan layar satu kalimat
- [ ] Elemen kunci berurutan prioritas visual, masing-masing merujuk AC
- [ ] Empat state terisi dengan perilaku yang konkret
- [ ] Responsif: apa yang disembunyikan, ditumpuk, atau dipindah di layar kecil
- [ ] Aksesibilitas: label, urutan fokus, kontras, pesan error yang terbaca screen reader
- [ ] Komponen dan token dari design system project; tanpa warna hex atau CSS inline
- [ ] Hal di luar cakupan ditulis

### 5. Simpan, render, serah terima

Simpan `docs/wireframe/<screen>.md`, render dengan `doc-html-render`
(`--logo-text UI`). Akhiri dengan:

```yaml
wireframe_handoff:
  path: docs/wireframe/<screen>.md
  mockup: docs/wireframe/<screen>.mockup.html   # atau null
  status: draft
  stories: [US-001, US-003]
  components: [form, table, dialog, toast]
  open_questions: []
  suggested_next: [arch-design]
```

## Template

```markdown
# Wireframe: <Nama Screen>

| Field | Value |
|---|---|
| Version | 0.1 |
| Status | Draft / Provisional / Review / Approved |
| Date | YYYY-MM-DD |
| User Stories | US-001, US-003 |
| Platform | Web / Mobile / Keduanya |
| Design System | <dari konvensi project> |

## 1. Purpose
<Satu tugas utama yang harus bisa diselesaikan user di layar ini.>

## 2. Key Elements
| # | Elemen | Komponen | Data / Isi | Aksi | AC |
|---|---|---|---|---|---|
| 1 | | | | | US-001 AC-1 |

## 3. States
| State | Kapan | Tampilan & perilaku |
|---|---|---|
| Empty | | |
| Loading | | |
| Error | | |
| Success | | |

## 4. Interactions
| Pemicu | Perilaku | Umpan balik |
|---|---|---|

## 5. Responsive
<Perubahan susunan di layar kecil dan besar.>

## 6. Accessibility
<Label, urutan fokus, kontras, pengumuman perubahan untuk screen reader.>

## 7. Sketch / Mockup
<Tautan sketsa SVG atau mockup HTML, atau `_N/A_`.>

### Jembatan desain (opsional)
<Bila layar digambar di alat desain (mis. FigCraft lewat `tool-figcraft`): path berkas desain, nama frame per state, tautan ekspor. Spesifikasi ini tetap sumber kebenaran; bila berbeda dengan gambar, ubah spesifikasi dulu lalu gambar ulang. Atau jalur tanpa alat: `skill wireframe` menghasilkan `<layar>.wireframe.html`. Atau `_N/A_`.>

## 8. Out of Scope
- 

## 9. Open Questions
| ID | Question | Owner | Blocking? |
|---|---|---|---|

## 10. Revision History
| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | YYYY-MM-DD | | Draft awal |
```
