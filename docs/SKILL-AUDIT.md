# Audit dan Verifikasi Skill

| Field | Value |
|---|---|
| Version | 1.2 |
| Date | 2026-11-28 |
| Cakupan | 57 folder skill lama (lihat bagian 4) |
| Sumber kebenaran status | Dokumen ini; skill hasil verifikasi masuk ke `skills/` dan Skill Map |

## 1. Ringkasan

Dari 57 folder, temuan awal berdasarkan nama dan isi yang sudah diperiksa:

- **Tiga generasi skill yang tumpang tindih.** Versi bernomor (`01-prd` ... `10-...`),
  versi bernama (`prd-baru`, `user-story`, `adr-baru`), dan versi `rakit-*`
  (`rakit-prd`, `rakit-user-story`, `rakit-adr`). Agent bisa memilih versi yang salah.
- **Kelompok `rakit-*` tampak seperti protokol kerja agen** (klaim tiket, task baru,
  status, sinkron progres, tanya manusia). Ini fondasi Lead Agent dan diusulkan menjadi
  domain baru `agent-`.
- **Skill pengetahuan teknologi** (Django, HTMX, PostgreSQL, dll.) cukup di-rename ke
  `stack-*`, dilengkapi metadata, dan dicek kemutakhiran versinya.
- **Nama organisasi dan project** (`rdp-*`, `RDP-UI`, contoh project di isi skill) perlu
  dipisah: bagian generik menjadi skill, bagian organisasi menjadi overlay.
- **Kemungkinan skill eksternal** (`find-skills`, `web-design-guidelines`, `baseline-ui`)
  sebaiknya disimpan apa adanya (vendor) agar mudah diperbarui dari sumbernya.
- **Bukan skill** (`aboutme`, `STATUS`) lebih tepat menjadi `AGENTS.md`, memori, atau
  dokumen project.

| Status / tindakan tersisa | Jumlah | Arti |
|---|---|---|
| **Selesai** | 57 | Semua sudah diverifikasi: dikonversi ke skills/, vendor/, arsip, atau diputuskan bukan skill |

## 2. Prosedur Verifikasi per Skill

Satu skill dianggap **terverifikasi** jika semua langkah ini lolos:

- [ ] 1. Baca `SKILL.md` dan file pendukung; tulis tujuan sebenarnya dalam satu kalimat
- [ ] 2. Cek tumpang tindih: `python scripts/skills_catalog.py search <kata kunci>`
- [ ] 3. Tetapkan nama `<domain>-<subjek>`, `type`, `phase`, `roles`, `tags`
- [ ] 4. Frontmatter standar (semua metadata di bawah `metadata`)
- [ ] 5. Generalisasi: tanpa nama organisasi, orang, project, path khusus, nomor skill, atau tier AI
- [ ] 6. Isi Bahasa Indonesia; heading template dokumen bahasa Inggris
- [ ] 7. Mode interaktif dan non-interaktif; kontrak `inputs`/`outputs`; blok handoff bila menghasilkan artefak
- [ ] 8. Dokumen output dirender lewat `doc-html-render`
- [ ] 9. Minimal 2 test case di `evals/`
- [ ] 10. `python scripts/skills_catalog.py build` lulus; versi naik; status di dokumen ini diperbarui; versi lama di-deprecate atau dihapus

## 3. Legenda Prioritas

| Prioritas | Arti |
|---|---|
| P1 | Alur inti produk dan fondasi Lead Agent; kerjakan lebih dulu |
| P2 | Dipakai rutin, tetapi bisa berjalan dengan versi lama sementara |
| P3 | Pelengkap; kerjakan saat batch lain selesai |

## 4. Backlog per Batch

### Batch 1: Alur produk dan arsitektur (P1)

| # | Folder lama | Usulan | Tindakan | Catatan | Status |
|---|---|---|---|---|---|
| 1 | `01-prd` | `product-prd` | Selesai | v2.1.1 | Selesai |
| 2 | `prd-baru` | `product-prd` | Selesai | Sumber rewrite | Selesai |
| 3 | `rakit-prd` | `product-prd` + `tool-rakit` | Merge | Struktur PRD ke product-prd; allowed_paths dan gerbang G1 ke tool-rakit | Selesai |
| 4 | `02-user-story` | `product-user-story` | Selesai | v2.0.1 | Selesai |
| 5 | `user-story` | `product-user-story` | Selesai | Sumber rewrite | Selesai |
| 6 | `rakit-user-story` | `product-user-story` | Merge | Sudah tercakup v2.0.1 (AC GWT, estimasi) | Selesai |
| 7 | `05-architecture-dan-adr` | `arch-design` + `arch-adr` | Selesai | Dipecah dua (v1.0.0 / v2.0.0) | Selesai |
| 8 | `adr-baru` | `arch-adr` | Merge | Semua aturan sudah tercakup v2.0.0 | Selesai |
| 9 | `rakit-adr` | `arch-adr` | Merge | Status Nygard/MADR tercakup v2.0.0 | Selesai |
| 10 | `rakit-db-design` | `arch-design` | Merge | Data model: key, FK, indeks, audit, soft delete, multi-tenant, migrasi tanpa downtime (v1.1.0) | Selesai |
| 11 | `03-roadmap` | `product-roadmap` | Rewrite | v2.0.0, draft-only + alasan perpindahan | Selesai |
| 12 | `roadmap-update` | `product-roadmap` | Merge | Digabung ke product-roadmap | Selesai |
| 13 | `04-wireframe` | `design-wireframe-spec` | Rewrite | v2.0.0, empat state wajib, design system proyek | Selesai |
| 14 | `wireframe-spec` | `design-wireframe-spec` | Merge | Digabung | Selesai |
| 15 | `rakit-proto` | `design-wireframe-spec` | Merge | Prototipe & mockup .mockup.html masuk wireframe spec | Selesai |

### Batch 2: Orkestrasi agen `rakit-*` (P1, fondasi Lead Agent)

| # | Folder lama | Usulan | Tindakan | Catatan | Status |
|---|---|---|---|---|---|
| 16 | `rakit` | `tool-rakit` | Rewrite | Hub RAKIT: prinsip, siklus, gerbang G1–G3, MCP/CLI | Selesai |
| 17 | `rakit-new-task` | `tool-rakit-new-task` | Rewrite |  | Selesai |
| 18 | `rakit-claim-ticket` | `tool-rakit-claim-ticket` | Rewrite |  | Selesai |
| 19 | `rakit-status` | `tool-rakit-status` | Rewrite |  | Selesai |
| 20 | `rakit-sync-progress` | `tool-rakit-sync-progress` | Rewrite | Sensor rahasia sebelum kirim | Selesai |
| 21 | `rakit-ask-human` | `tool-rakit-ask-human` | Rewrite |  | Selesai |
| 22 | `STATUS` | `doc-project-status` | Review | Dijadikan skill pengelola STATUS.md + template AGENTS.md | Selesai |

### Batch 3: Delivery dan kualitas (P1–P2)

| # | Folder lama | Usulan | Tindakan | Catatan | Status |
|---|---|---|---|---|---|
| 23 | `06-development-ai-assisted` | `dev-ai-assisted-workflow` | Rewrite | Bagian RAKIT dipindah ke tool-rakit | Selesai |
| 24 | `pola-kode-senior` | `dev-code-patterns` | Generalize | Contoh Python di references; RDP-UI dihapus | Selesai |
| 25 | `django-pecah-file-gemuk` | `dev-refactor-large-files` | Generalize | Proses generik; detail Django di references/django.md | Selesai |
| 26 | `07-dokumentasi-modul` | `doc-module` | Rewrite | Template di assets/ | Selesai |
| 27 | `api-documentation` | `doc-api` | Rewrite | OpenAPI generik; drf-spectacular di references | Selesai |
| 28 | `08-test-uat-release` | `qa-uat-release` | Rewrite | Versi & catatan rilis dipindah ke ops-release | Selesai |
| 29 | `rakit-uat` | `tool-rakit-uat` | Rewrite | Versi generik `qa-uat-release` menyusul di Batch 3 | Selesai |
| 30 | `09-quality-gate-checklist` | `qa-quality-gate` | Rewrite | DoR/DoD generik | Selesai |
| 31 | `rakit-verify` | `tool-rakit-verify` | Rewrite | Versi generik `qa-quality-gate` menyusul | Selesai |
| 32 | `rakit-release` | `tool-rakit-release` | Rewrite | Versi generik `ops-release` menyusul | Selesai |
| 33 | `versioning` | `ops-release` | Review | SemVer + Keep a Changelog; tanpa tag/push otomatis | Selesai |
| 34 | `VPS-Deploy` | `ops-deploy-vps` | Generalize | v2.0.0; temuan HIGH (installer di-pipe ke shell) diperbaiki; konfirmasi sebelum sudo | Selesai |

### Batch 4: UI dan design system (P2)

| # | Folder lama | Usulan | Tindakan | Catatan | Status |
|---|---|---|---|---|---|
| 35 | `dasa-ui` | `stack-dasa-ui` | Rewrite | v1.0.0 dari Dasa UI v2 (ui.dasa.my.id) + aturan form lama; ada evals | Selesai |
| 36 | `RDP-UI` | `stack-rdp-ui` → arsip | Generalize | Diarsipkan, digantikan `stack-dasa-ui` | Selesai |
| 37 | `baseline-ui` | `vendor/baseline-ui` | Vendor | Diimpor ke vendor/ (lisensi perlu dikonfirmasi) | Selesai |
| 38 | `web-design-guidelines` | `vendor/web-design-guidelines` | Vendor | Diimpor ke vendor/ (upstream vercel-labs) | Selesai |
| 39 | `stitch` | `vendor/stitch` | Vendor | Skill Google Stitch, diimpor ke vendor/ | Selesai |
| 40 | `PicoCSS` | `stack-picocss` | Generalize | v2.0.0; description diperbaiki | Selesai |
| 41 | `alpine-js` | `stack-alpinejs` | Rename |  | Selesai |
| 42 | `HTMX` | `stack-htmx` | Rename | v2.0.0; description diperbaiki | Selesai |
| 43 | `Django-Cotton` | `stack-django-cotton` | Generalize | v2.0.0; token design system generik | Selesai |

### Batch 5: Stack backend, data, dan mobile (P2)

| # | Folder lama | Usulan | Tindakan | Catatan | Status |
|---|---|---|---|---|---|
| 44 | `Django` | `stack-django` | Generalize | v2.0.0; SSO generik | Selesai |
| 45 | `DRF` | `stack-drf` | Generalize | v2.0.0; rujukan US/ADR internal dihapus | Selesai |
| 46 | `Celery` | `stack-celery` | Generalize | v2.0.0; contoh proyek diganti generik | Selesai |
| 47 | `PostgreSQL` | `stack-postgresql` | Rename | v2.0.0; description diperbaiki | Selesai |
| 48 | `MinIO` | `stack-minio` | Generalize | v2.0.0; pola snapshot & kredensial tenant generik | Selesai |
| 49 | `pytest-django` | `stack-pytest-django` | Rename | Perintah mengikuti konvensi proyek (uv opsional) | Selesai |
| 50 | `flutter` | `stack-flutter` | Rename | Dipecah ke 2 file references; nama proyek dihapus | Selesai |

### Batch 6: Tools, meta, dan keamanan (P2–P3)

| # | Folder lama | Usulan | Tindakan | Catatan | Status |
|---|---|---|---|---|---|
| 51 | `10-strategi-tooling-ai-token` | `meta-ai-token-strategy` | Rewrite | Nama model dipindah ke konfigurasi proyek | Selesai |
| 52 | `context7-mcp` | `tool-context7` | Rename | Diterjemahkan; fallback bila MCP tidak ada | Selesai |
| 53 | `graphify` | - (eksternal) | Rename | Tidak disalin: skill dibuat dan diperbarui oleh `graphify install` (paket `graphifyy`) sesuai versinya | Selesai |
| 54 | `find-skills` | `vendor/find-skills` | Vendor | Diimpor ke vendor/ (upstream vercel-labs) | Selesai |
| 55 | `rdp-security` | `sec-baseline` | Generalize | Generik; aturan khas organisasi masuk overlay | Selesai |
| 56 | `rdp-tooling` | - (AGENTS.md) | Review | Bukan skill: aturan perintah proyek ditaruh di AGENTS.md proyek (contoh di doc-project-status/assets) | Selesai |
| 57 | `aboutme` | `meta-developer-profile` | Rewrite | Skill generik + template; profil pribadi di `local/developer-profile.md` (tidak di-commit) | Selesai |

## 5. Usulan Skill Baru

| Usulan | Domain | Kenapa perlu | Prioritas |
|---|---|---|---|
| `meta-skill-authoring` | meta | Membuat dan merevisi skill sesuai CONVENTIONS (Skill Creator + validator + evals) agar standar tidak bergantung ingatan | P1 |
| `agent-handoff` | agent | Satu skema handoff untuk semua skill (`prd_handoff`, `adr_handoff`, ...) dan validasinya; dasar komunikasi Lead Agent | P1 |
| `arch-api-contract` | arch | Desain kontrak OpenAPI sebelum implementasi (API-first); `doc-api` fokus ke publikasi dokumentasi | P1 |
| `dev-code-reading` | dev | Memahami codebase dan analisis dampak sebelum mengubah kode; dibutuhkan role developer | P1 |
| `dev-debugging` | dev | Alur debug sistematis: reproduksi, isolasi, akar masalah, perbaikan, test regresi | P1 |
| `dev-code-review` | dev | Review perubahan (correctness, keamanan, keterbacaan); berbeda dari quality gate rilis | P1 |
| `qa-test-plan` | qa | Turunkan acceptance criteria menjadi test case dan strategi pengujian | P2 |
| `product-discovery` | product | Sintesis interview/observasi menjadi masalah tervalidasi sebelum PRD | P2 |
| `sec-threat-model` | sec | Threat model ringan (STRIDE) per fitur sebelum build | P2 |
| `data-migration` | data | Migrasi skema dan data dengan rencana rollback | P2 |
| `ops-runbook` | ops | Runbook operasional dan postmortem insiden | P3 |
| `ops-observability` | ops | Standar log, metric, trace, dan alert | P3 |

## 6. Rencana Eksekusi

| Tahap | Isi | Hasil |
|---|---|---|
| 1 | Sisa Batch 1 (roadmap, wireframe, merge versi `rakit-*` produk) | Alur PRD → Story → Design/ADR → Wireframe lengkap |
| 2 | Batch 2 (`agent-*`) + `agent-handoff` + `meta-skill-authoring` | Fondasi Lead Agent dan standar pembuatan skill |
| 3 | Batch 3 + `dev-code-reading`, `dev-debugging`, `dev-code-review` | Role developer dan QA lengkap |
| 4 | Batch 4–5 (rename `stack-*`, vendor eksternal) | Bisa dikerjakan per kelompok sekaligus karena polanya sama |
| 5 | Batch 6 + sisa usulan skill baru | Katalog lengkap; versi lama dihapus |

Cara tercepat mengerjakan: hubungkan folder skill lama ke sesi ini (atau lampirkan
beberapa `SKILL.md` sekaligus per batch), lalu minta "verifikasi Batch N".

## 7. Kebijakan Skill Eksternal (Vendor)

- Simpan di `vendor/<nama>/` apa adanya, tambahkan `metadata.source` (URL) dan versi.
- Jangan diedit; penyesuaian organisasi ditulis sebagai overlay atau skill sendiri.
- Ikut dipasang oleh `install_skills.py` hanya bila dipilih eksplisit.

## 8. Risiko

| Risiko | Dampak | Mitigasi |
|---|---|---|
| Skill lama dihapus sebelum pengganti diuji | Kemampuan hilang di tengah pekerjaan | Deprecate dulu, uji pengganti dengan evals, baru hapus |
| Folder `rakit-*` dipakai alur aktif | Rename memutus rujukan antar skill | Periode transisi: nama lama berstatus deprecated dengan `replaced-by` |
| Dua versi skill aktif bersamaan | Agent memakai versi lama | `install_skills.py --prune` dan hapus manual versi lama di folder agent |
| Skill `stack-*` usang | Kode mengikuti API lama | `last-reviewed` + `review_days`, cek dokumentasi terbaru (mis. via Context7) |
| Skill eksternal diedit lokal | Sulit mengambil pembaruan | Kebijakan vendor di bagian 7 |
