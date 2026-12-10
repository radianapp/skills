# Panduan Domain Skill (`taxonomy.yaml`)

Dokumen ini menjelaskan fungsi, batasan, dan contoh untuk setiap **domain** yang terdaftar di `taxonomy.yaml`. Setiap skill di repositori ini **wajib** memakai salah satu domain tersebut sebagai prefix nama (`<domain>-<subjek>`) dan nilai `metadata.domain`.

## Daftar Domain

### 1. Siklus Pengembangan Produk & Perangkat Lunak

| Domain | Untuk Apa | Contoh Skill | Bukan Untuk |
|---|---|---|---|
| **`product`** | Menetapkan *apa* yang dibangun dan *kenapa*: discovery ide, PRD, user story, acceptance criteria, prioritas roadmap. | `product-prd`, `product-user-story`, `product-roadmap`, `product-blueprint-architect` | Desain UI/wireframe (`design`), keputusan arsitektur teknis (`arch`), atau penulisan kode (`dev`). |
| **`design`** | Merancang pengalaman dan antarmuka pengguna: wireframe, spesifikasi layar, alur interaksi UI/UX, desain form. | `design-wireframe-spec`, `design-form-ux` | Implementasi CSS/komponen framework tertentu (`stack-dasa-ui`, `stack-picocss`) atau arsitektur sistem (`arch`). |
| **`arch`** | Merancang solusi teknis lintas komponen: desain arsitektur sistem, ERD/skema database, integrasi antar layanan, dan ADR (*Architecture Decision Record*). | `arch-design`, `arch-db-design`, `arch-adr` | Kebutuhan bisnis/PRD (`product`) atau implementasi kode harian (`dev`). |
| **`dev`** | Menulis, membaca, merapikan, dan meninjau kode: pola kode, refactor, debugging, code review, workflow git, dan alur coding harian. | `dev-code-patterns`, `dev-debugging`, `dev-refactor-large-files`, `dev-code-review`, `dev-git-workflow` | Pengetahuan spesifik satu framework/library (`stack`), strategi pengujian QA (`qa`), atau deploy server (`ops`). |
| **`qa`** | Memastikan mutu sebelum rilis: strategi test, quality gate (DoR/DoD), rencana pengujian, dan UAT. | `qa-test-strategy`, `qa-quality-gate`, `qa-uat-release` | Konvensi unit test spesifik satu framework (`stack-pytest-django`) atau audit keamanan (`sec`). |
| **`ops`** | Menjalankan sistem di produksi: CI/CD, deployment, release/changelog/SemVer, observability, dan runbook insiden. | `ops-ci-cd`, `ops-deploy-vps`, `ops-release`, `ops-observability`, `ops-runbook` | Konfigurasi container/tool spesifik (`stack-docker`) atau keamanan aplikasi (`sec`). |
| **`sec`** | Menjaga keamanan aplikasi dan data: baseline keamanan (OWASP/ASVS), threat modeling, dan review kerentanan. | `sec-baseline`, `sec-threat-model` | Hardening server/VPS operasional (`ops-deploy-vps`). |
| **`data`** | Pemodelan data, analisis data, pipeline ELT/ETL, dan rekayasa data. | `data-modeling`, `data-pipeline` | Desain tabel transaksional aplikasi (`arch-db-design`) atau optimasi query framework spesifik (`stack-postgresql`). |

### 2. Dokumentasi, Teknologi, & Alat

| Domain | Untuk Apa | Contoh Skill | Bukan Untuk |
|---|---|---|---|
| **`doc`** | Dokumentasi teknis dan analisis sistem yang sudah ada: dokumentasi modul, kontrak API/OpenAPI, analisis halaman/alur, status proyek, dan renderer dokumen (`doc-html-render`). | `doc-api`, `doc-module`, `doc-page`, `doc-workflow`, `doc-project-status`, `doc-html-render` | Penulisan naskah editorial/artikel/buku (`media`) atau dokumen produk sebelum kode dibuat (`product`). |
| **`stack`** | Pengetahuan teknologi spesifik yang cepat berubah: framework, library, database, CSS design system, dan perkakas bahasa. | `stack-django`, `stack-htmx`, `stack-postgresql`, `stack-flutter`, `stack-dasa-ui` | Proses atau metodologi agnostik-teknologi (`dev`, `arch`, `qa`). |
| **`tool`** | Panduan memakai aplikasi, CLI eksternal, atau server MCP tertentu. | `tool-context7`, `tool-figcraft`, `tool-rakit` | Library pemrograman yang diimpor di kode aplikasi (`stack`). |

### 3. Konten, Pemasaran, & Ekosistem Agen

| Domain | Untuk Apa | Contoh Skill | Bukan Untuk |
|---|---|---|---|
| **`media`** | Produksi konten kreatif dan editorial: riset ide konten, penulisan dan penyuntingan naskah (artikel, esai, buku, skrip, newsletter), storyboard, suara, video, dan gambar. | `media-editorial-writing`, `media-scriptwriting` | Dokumentasi teknis kode/API (`doc`) atau distribusi/iklan/SEO (`marketing`). |
| **`marketing`** | Distribusi konten dan pertumbuhan: penulisan caption/copy kampanye, SEO, strategi kampanye, dan analitik performa pemasaran. | `marketing-seo-audit`, `marketing-campaign` | Produksi naskah panjang atau aset kreatif mentah (`media`). |
| **`meta`** | Mengelola ekosistem skill, agen AI, memori agen, profil developer, dan efisiensi token/prompt. | `meta-skill-library`, `meta-agent-memory`, `meta-ai-token-strategy`, `meta-developer-profile` | Protokol koordinasi antar-agen saat mengerjakan task (`agent`). |
| **`agent`** | Protokol kerja operasional agen: klaim tiket, pelaporan progres, eskalasi ke manusia (`ask-human`), dan serah terima (`handoff`). | `agent-ask-human`, `agent-handoff` | Pengelolaan pustaka skill atau konfigurasi AI itu sendiri (`meta`). |
| **`org`** | Konvensi, kebijakan, atau alur kerja khusus satu organisasi atau project. **Hanya dipakai di repo overlay/project**, bukan di repo inti generik. | `org-code-style`, `org-release-checklist` | Skill generik yang bisa dipakai lintas project/organisasi. |

---

## Jika Skill Tidak Masuk ke Domain yang Ada

Jangan mengarang prefix domain baru langsung di nama skill atau frontmatter, karena validator (`scripts/skills_catalog.py`) akan menolaknya. Ikuti alur berikut:

1. **Konsultasikan pemetaan ke AI:** Jelaskan kemampuan skill yang ingin dibuat, lalu minta AI menilai domain yang paling mendekati berdasarkan tabel di atas dan `taxonomy.yaml`. Sering kali kemampuan baru ternyata masuk ke domain yang sudah ada (misalnya tulisan non-teknis masuk `media`, bukan `doc`; utilitas workflow AI masuk `meta`).
2. **Jika tidak ada domain yang cocok, usulkan domain baru:** AI menyarankan nama domain baru (huruf kecil, singkat, jelas cakupannya) beserta alasan mengapa domain yang ada tidak memadai.
3. **Minta persetujuan user sebelum mengubah `taxonomy.yaml`:** Penambahan domain baru di `taxonomy.yaml` harus disetujui user terlebih dahulu, lalu didokumentasikan di file ini (`docs/DOMAINS.md`).
