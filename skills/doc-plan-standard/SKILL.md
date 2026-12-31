---
name: doc-plan-standard
description: >-
  Standar penataan dokumentasi perencanaan proyek lintas repositori: root bersih
  (hanya README.md dan file konfigurasi), satu folder datar docs/plan/ berisi
  Markdown sebagai sumber kebenaran dengan nama stabil bernomor urut tetap
  (00-99) tanpa sufiks versi, output render HTML dipisah ke docs/_html/
  (diabaikan Git), aset bersama di docs/assets/, dan arsip aman di
  docs/_archive/. Pakai saat menyiapkan struktur dokumentasi proyek baru,
  merapikan folder docs atau root yang tercecer, menetapkan konvensi penamaan
  dokumen perencanaan, atau mengaudit kepatuhan struktur docs/plan/. Bukan untuk
  merender Markdown ke HTML (pakai doc-html-render) atau menulis isi PRD, User
  Stories, maupun ADR (pakai product-prd, product-user-story, atau arch-adr).
metadata:
  version: "1.0.0"
  status: draft
  domain: doc
  type: process
  phase: any
  roles: "product-manager, architect, tech-writer, developer, lead-agent"
  tags: "docs, plan, standard, structure, naming, archive, sop, markdown"
  inputs: "struktur folder proyek saat ini atau permintaan penataan dokumentasi perencanaan proyek baru maupun lama"
  outputs: "struktur folder docs/plan/ yang rapi, README.md dengan Document Map, .gitignore, .doc-html-render.yaml, dan arsip file lama di docs/_archive/"
  requires: ""
  next: "doc-html-render"
  dependencies: "Git (opsional untuk riwayat revisi); skill doc-html-render bila perlu render HTML"
  limitations: "Tidak merender Markdown ke HTML (pakai doc-html-render), tidak menulis isi PRD/ADR, dan tidak pernah menghapus permanen file lama (selalu pindahkan ke docs/_archive/)."
  example: "Rapikan folder docs proyek ini ke standar docs/plan/ agar tidak tercecer lagi"
  last-reviewed: "2026-12-31"
---
# Doc Plan Standard

Menjaga dokumentasi perencanaan proyek tetap rapi, mudah dibaca manusia maupun agen AI,
bebas duplikasi `.md`/`.html` di Git, dan konsisten lintas repositori.

Ikuti konvensi proyek di `AGENTS.md` atau `CLAUDE.md` jika sudah ditetapkan; jika belum,
terapkan standar default di bawah ini.

## Prinsip

1. **Root repositori selalu bersih.** Root hanya berisi `README.md`, berkas konfigurasi
   proyek (`.gitignore`, `.doc-html-render.yaml`, `pyproject.toml`/`package.json`), serta
   folder kode dan `docs/`. Menaruh `DISCOVERY.md`, `DECISIONS.md`, `MANIFEST.txt`, atau
   hasil render `README.html` di root membuat pengunjung dan agen AI bingung mencari pintu
   masuk proyek.
2. **Satu folder perencanaan datar (`docs/plan/`).** Hindari puluhan subfolder bersarang per
   topik (`docs/prd/`, `docs/adr/`, `docs/wireframe/`). Urutan baca dijaga sepenuhnya oleh
   nomor urut 2 digit (`00`–`99`), sehingga seluruh peta proyek terlihat dalam satu layar.
3. **Markdown adalah sumber kebenaran tunggal (`.md`-only di Git).** Jangan menyimpan
   pasangan `.html` hasil render di samping `.md` di dalam `docs/plan/` atau memasukkannya
   ke Git, karena HTML hasil render memperbesar *diff*, cepat basi, dan memboroskan token
   saat dibaca agen. Pengecualian hanya untuk artefak HTML interaktif murni yang memang
   tidak memiliki sumber `.md` (seperti diagram alur `10-workflow.html`).
4. **Output render HTML terpisah dan diabaikan Git (`docs/_html/`).** Saat butuh tampilan
   browser, cetak PDF, atau lampiran klien, arahkan hasil render `doc-html-render` ke
   `docs/_html/` yang terdaftar di `.gitignore`.
5. **Nama file aktif stabil, versi di metadata & Git.** Menaruh `-v01.00` pada file aktif
   memutus tautan di `README.md` dan mengacaukan `git log --follow` setiap kali ada revisi
   kecil. Catat versi aktif pada tabel metadata di bagian atas dokumen (`Version`, `Status`,
   `Date`, `Owner`) dan riwayat Git. Sufiks `-v<VV>.<RR>` hanya dipakai untuk snapshot rilis
   beku di `docs/_archive/`.
6. **Arsip aman, bukan hapus permanen.** Saat merapikan proyek lama, pindahkan seluruh file
   legacy, draf lama, atau hasil eksperimen ke `docs/_archive/<versi-atau-tanggal>/` agar
   tidak ada konteks penting yang hilang tanpa sengaja.

## Struktur Folder Baku

```text
<project-root>/
├── README.md                  # Pintu masuk utama & tabel Document Map ke docs/plan/
├── .doc-html-render.yaml      # Konfigurasi tema, logo, dan favicon render HTML
├── .gitignore                 # Mencantumkan docs/_html/
└── docs/
    ├── plan/                  # Satu folder datar (.md-only + HTML interaktif murni)
    │   ├── 00-discovery.md
    │   ├── 00-decisions.md
    │   ├── 00-vision.md
    │   ├── 01-prd.md
    │   ├── 02-user-stories.md
    │   ├── 03-adr.md
    │   ├── 04-wireframe.md
    │   ├── 05-stitch-prompts.md
    │   ├── 06-database.md
    │   ├── 07-qa-uat.md
    │   ├── 08-deployment.md
    │   ├── 09-legal.md
    │   ├── 10-workflow.html   # Pengecualian: diagram interaktif murni (tanpa .md)
    │   └── 99-standar-docs.md # Panduan ringkas standar proyek (opsional)
    ├── assets/                # Aset statis dokumentasi (favicon.svg, diagram SVG/PNG)
    ├── _html/                 # Output render HTML on-demand (DIABAIKAN GIT)
    └── _archive/              # Snapshot rilis berversi & file legacy
```

## Konvensi Penamaan & Nomor Urut Baku

### File aktif di `docs/plan/`
Format: `<NN>-<slug>.md` (huruf kecil, `kebab-case`, maksimal 2 kata, tanpa sufiks versi).

| No | Slug Baku | Peran Dokumen |
| --- | --- | --- |
| `00` | `discovery`, `decisions`, `vision` | Fondasi: Discovery Brief, Decision Log, Visi & Monetisasi |
| `01` | `prd` | Product Requirements Document (Scope, FR, NFR, Edge Cases) |
| `02` | `user-stories` | Aktor, Epic, User Stories (Given/When/Then), keterlacakan FR |
| `03` | `adr` | Architecture Decision Records |
| `04` | `wireframe` | Spesifikasi layar, 4 state wajib, navigasi, peta endpoint |
| `05` | `stitch-prompts` | Prompt desain UI / `DESIGN.md` |
| `06` | `database` | Skema tabel, ERD, indeks, retensi data |
| `07` | `qa-uat` | Piramida tes, matriks Test Case, gerbang rilis |
| `08` | `deployment` | Lingkungan, layanan, keamanan, backup/restore, estimasi biaya |
| `09` | `legal` | Privasi data, TOS/hak cipta, regulasi, prosedur insiden |
| `10` | `workflow` | Diagram alur interaktif (`.html` mandiri) |
| `99` | `standar-docs` | Dokumen meta/panduan standar (selalu di bagian paling bawah) |

### File snapshot rilis di `docs/_archive/`
Saat membekukan rilis mayor (mis. `v1.0` sebelum masuk `v2.0`), salin isi `docs/plan/` ke
`docs/_archive/v01.00/` dengan format `<NN>-<slug>-v01.00.md`.

### Konfigurasi `.doc-html-render.yaml`

```yaml
project: Nama Proyek
project_version: 1.0.0
theme: dasa-ui-v3
logo_text: XX
favicon: docs/assets/favicon.svg
web_fonts: false
lang: id
```

Sesuaikan `theme`, `logo_text`, dan path `favicon` dengan identitas masing-masing proyek.

## Alur Kerja

### A. Menyiapkan Proyek Baru
1. Buat folder `docs/plan/`, `docs/assets/`, `docs/_html/`, dan `docs/_archive/`.
2. Tambahkan `docs/_html/` ke `.gitignore`.
3. Buat `.doc-html-render.yaml` di root proyek dan taruh favicon/aset di `docs/assets/`.
4. Buat `README.md` di root dengan tabel `Document Map` yang menautkan langsung ke
   `docs/plan/<NN>-<slug>.md`.

### B. Merapikan Proyek Lama (Migrasi Aman)
1. Inventarisasi seluruh dokumen perencanaan di root dan subfolder `docs/`.
2. Buat `docs/plan/`, `docs/assets/`, `docs/_html/`, dan `docs/_archive/legacy/`.
3. Pindahkan versi aktif terbaru dari tiap dokumen ke `docs/plan/` dengan nama stabil
   `<NN>-<slug>.md` (biarkan HTML interaktif murni sebagai `10-workflow.html`).
4. Pindahkan seluruh HTML hasil render (termasuk `README.html`) ke `docs/_html/` dan
   daftarkan `docs/_html/` di `.gitignore`.
5. Pindahkan file lepas di root (selain `README.md` dan file konfigurasi) serta subfolder
   lama di `docs/` ke `docs/_archive/legacy/` — jangan hapus permanen.
6. Perbarui seluruh tautan `Document Map` di `README.md` agar mengarah ke `docs/plan/`.
7. Sarankan commit terpisah khusus penataan struktur (`docs: apply docs/plan standard`).

### C. Mengaudit Kepatuhan
Periksa 5 butir berikut dan laporkan temuan (Lulus / Perlu Perbaikan):
1. Root bebas file perencanaan lepas dan bebas `README.html`.
2. `docs/plan/` datar (tanpa subfolder), `.md`-only (kecuali HTML interaktif murni), dan
   tanpa sufiks `-vXX.RR` pada nama file aktif.
3. Setiap dokumen aktif punya tabel metadata (`Version`, `Status`, `Date`, `Owner`).
4. `docs/_html/` terdaftar di `.gitignore`.
5. Semua tautan di `README.md` valid menuju `docs/plan/`.

## Handoff

```yaml
doc_plan_standard_handoff:
  mode: init | migrate | audit
  root_clean: true
  plan_files: [<daftar file di docs/plan/>]
  moved_html: [<daftar HTML yang dipindah ke docs/_html/>]
  archived_to: <path docs/_archive/... atau "">
  gitignore_updated: true
  next_step: "Jalankan doc-html-render bila membutuhkan output HTML di docs/_html/"
```
