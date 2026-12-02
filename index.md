# Katalog Skill

| Field | Value |
|---|---|
| Version | 0.15.0 |
| Diperbarui | 2026-12-02 |
| Sumber | Dibuat otomatis oleh `scripts/skills_catalog.py build`. Jangan diedit manual. |

## 1. Ringkasan

Katalog ini menjelaskan semua skill: apa yang bisa dikerjakan, cara memakainya, apa yang dibutuhkan, keterbatasannya, dan cocok dipakai untuk apa. Skill dikelompokkan menjadi paket kerja yang dijalankan Lead Agent.

| Item | Jumlah |
|---|---|
| Skill aktif (repo) | 46 |
| Skill eksternal (vendor) | 9 |
| Skill dari upstream | 0 |
| Paket kerja | 2 |
| Role agen | 11 |
| Skill direncanakan | 14 |
| Lulus verifikasi statis (validator + pemindaian keamanan) | 45/46 |
| Punya test case perilaku (evals) | 35/46 |
| Evals sudah dijalankan | 34/46 |

## 2. Cara Memakai Skill

1. **Pasang** skill ke AI agent: `python scripts/install_skills.py --target agents claude` (lihat `docs/INSTALL.html`).
2. **Minta seperti biasa.** Agent memilih skill dari `description`; contoh permintaan ada di setiap skill di bawah.
3. **Panggil eksplisit** bila perlu: sebut nama skill di prompt, atau `/nama-skill` di agent yang mendukung slash command.
4. **Urutan prioritas**: permintaan user > konvensi proyek (`AGENTS.md`, ADR) > profil developer > default skill.
5. **Dokumen** yang dihasilkan selalu Markdown + HTML (lewat `doc-html-render`).

## 3. Paket Kerja

Paket = resep kerja: tahapan, agen yang mengerjakan, skill yang dipakai, dan gate persetujuan manusia. Lead Agent menjalankan paket; agen pekerja memegang skill domain. Konsep lengkap: `docs/PACKAGES.html`.

| Paket | Status | Tujuan | Kesiapan skill |
|---|---|---|---|
| **Fitur Software dari Ide sampai Rilis** (`fitur-software`) | active | Mengubah ide fitur menjadi fitur yang dirilis, terdokumentasi, dan terlacak dari kebutuhan sampai kode. | 17/20 |
| **Membuat Video Viral** (`video-viral`) | draft | Menghasilkan video pendek (15–60 detik) yang siap tayang di TikTok, Reels, atau Shorts beserta caption, thumbnail, dan laporan performa. | 1/13 |

### Paket: Fitur Software dari Ide sampai Rilis

Fitur baru atau perubahan besar pada aplikasi web.

**Lead Agent** (`lead-agent`): `meta-package-runner` _(rencana)_, `agent-handoff` _(rencana)_, `agent-ask-human` _(rencana)_

| Tahap | Agen | Skill | Output | Gate manusia |
|---|---|---|---|---|
| S1 Kebutuhan (PRD) | `product-manager` | `product-prd` | docs/prd/&lt;slug&gt;.md | PRD Approved |
| S2 User story | `product-manager` | `product-user-story` | docs/user-stories/&lt;slug&gt;.md | - |
| S3 Desain & keputusan | `architect` | `arch-design`, `arch-adr` | docs/architecture/&lt;slug&gt;.md + ADR | ADR besar Accepted |
| S4 Wireframe | `designer` | `design-wireframe-spec` | docs/wireframe/&lt;screen&gt;.md | - |
| S5 Implementasi | `developer` | `dev-ai-assisted-workflow`, `dev-code-patterns`, `doc-module`, `stack-django`, `stack-htmx`, `stack-drf`, `stack-pytest-django` | kode + test | - |
| S6 Verifikasi & UAT | `qa-engineer` | `qa-quality-gate`, `qa-uat-release`, `sec-baseline` | laporan uji | UAT disetujui |
| S7 Rilis & deploy | `devops` | `ops-release`, `ops-deploy-vps` | rilis + CHANGELOG | - |

Input: Ide atau masalah, bukti (data, keluhan, interview); Repo proyek dan konvensi (AGENTS.md)

Output: PRD, user story, desain arsitektur, ADR, wireframe; Kode + test, laporan verifikasi, rilis

### Paket: Membuat Video Viral

Kampanye produk, edukasi, atau brand awareness lewat video vertikal pendek.

**Lead Agent** (`lead-agent`): `meta-package-runner` _(rencana)_, `agent-handoff` _(rencana)_, `agent-ask-human` _(rencana)_

| Tahap | Agen | Skill | Output | Gate manusia |
|---|---|---|---|---|
| S1 Riset tren & audiens | `content-strategist` | `marketing-trend-research` _(rencana)_ | brief-tren.md (tren, format yang sedang naik, kebiasaan audiens) | - |
| S2 Konsep & hook | `content-strategist` | `media-hook-ideation` _(rencana)_ | konsep.md (3 konsep, hook 3 detik pertama, alasan) | Manusia memilih 1 konsep |
| S3 Naskah | `scriptwriter` | `media-video-script` _(rencana)_ | naskah.md (hook, isi, CTA, durasi per adegan) | Manusia menyetujui naskah |
| S4 Storyboard & aset | `video-editor` | `media-storyboard` _(rencana)_ | storyboard.md + aset gambar/video | - |
| S5 Suara & musik | `video-editor` | `media-voiceover` _(rencana)_ | voiceover.wav + musik berlisensi | - |
| S6 Editing & subtitle | `video-editor` | `media-video-editing` _(rencana)_ | video.mp4 (9:16) + subtitle.srt | - |
| S7 Thumbnail, caption, hashtag | `marketer` | `marketing-caption-seo` _(rencana)_ | thumbnail.png + caption.md | - |
| S8 QA konten & kepatuhan | `video-editor` | `media-content-qa` _(rencana)_ | qa-checklist.md (hak cipta musik, klaim, rasio, durasi, keterbacaan subtitle) | Manusia menyetujui publikasi |
| S9 Publikasi & ukur | `marketer` | `marketing-publish-analytics` _(rencana)_, `doc-html-render` | laporan-performa.html (views, retensi, share) dan pelajaran untuk S1 | - |

Input: Topik, produk, atau pesan utama; Audiens target dan platform; Durasi dan gaya (talking head, animasi, b-roll); Aset brand (logo, warna, font) bila ada

Output: video final .mp4 (9:16) + subtitle .srt; thumbnail + caption + hashtag; laporan performa 48 jam dan 7 hari

## 4. Alur per Fase

| Fase | Keterangan | Skill |
|---|---|---|
| discover | Menggali masalah dan peluang | - |
| define | Menetapkan kebutuhan (PRD, user story) | `product-prd`, `product-roadmap`, `product-user-story`, `tool-rakit-new-task` |
| design | Merancang solusi (UX, arsitektur, ADR) | `arch-adr`, `arch-design`, `design-wireframe-spec`, `doc-api`, `sec-baseline`, `tool-figcraft` |
| build | Implementasi dan code review | `dev-ai-assisted-workflow`, `dev-ai-cli-integration`, `dev-code-patterns`, `dev-refactor-large-files`, `doc-module`, `stack-alpinejs`, `stack-celery`, `stack-dasa-ui`, `stack-django`, `stack-django-cotton`, `stack-drf`, `stack-flutter`, `stack-htmx`, `stack-minio`, `stack-picocss`, `stack-postgresql`, `stack-pytest-django`, `tool-context7`, `tool-rakit-claim-ticket`, `tool-rakit-sync-progress` |
| verify | Pengujian, quality gate, UAT | `qa-quality-gate`, `qa-uat-release`, `tool-rakit-uat`, `tool-rakit-verify` |
| release | Rilis dan deploy | `ops-deploy-vps`, `ops-release`, `tool-rakit-release` |
| operate | Operasional, monitoring, insiden | - |
| any | Lintas fase (utilitas, format output) | `doc-html-render`, `doc-project-status`, `meta-agent-memory`, `meta-ai-token-strategy`, `meta-developer-profile`, `meta-skill-library`, `tool-rakit`, `tool-rakit-ask-human`, `tool-rakit-status` |

## 5. Domain: product

Discovery, PRD, user story, roadmap.

### product-prd

> Susun atau revisi Product Requirements Document (PRD) untuk produk, project, atau fitur besar: problem statement, goals dan non-goals, success metric SMART, persona, scope, functional dan non-functional requirements, risiko, dan open questions. Pakai saat user atau agen orkestrator minta "buat PRD", "product spec", "dokumen requirement", "dokumen kebutuhan produk", atau ingin menetapkan apa yang dibangun dan kenapa sebelum desain atau arsitektur dimulai, termasuk memperbarui atau menaikkan versi PRD yang sudah ada. Bukan untuk desain teknis (ADR/arsitektur), user story, atau tugas coding biasa.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | product-manager, product-owner, business-analyst · fase define · tipe process |
| Contoh permintaan | Buatkan PRD fitur pengingat jatuh tempo invoice, 38% invoice telat bayar |
| Dependensi | Tidak ada; opsional doc-html-render untuk HTML |
| Keterbatasan | Tidak memutuskan solusi teknis; metric butuh data baseline dari user; tidak menyetujui PRD sendiri |
| Input | ide produk atau fitur; bukti masalah (interview, data, tiket); target user; batasan |
| Output | file PRD Markdown (default docs/prd/&lt;slug&gt;.md), render HTML, dan handoff |
| Sebelumnya / berikutnya | - / `product-user-story`, `arch-design` |
| Tag | `prd` `requirements` `scope` `success-metrics` `product-spec` |
| Versi · status | 2.2.0 · active |
| Verifikasi | statis lulus · evals 3/3 (2026-12-02) |
| Lokasi | [skills/product-prd/SKILL.md](skills/product-prd/SKILL.md) |

### product-roadmap

> Susun draft pembaruan roadmap produk format Now / Next / Later / Parked dari PRD, user story, ADR, dan jejak git, lalu tampilkan perbedaannya dengan roadmap yang berlaku beserta alasan setiap perpindahan. Pakai saat user atau agen minta "update roadmap", "review roadmap bulanan", "susun prioritas fitur", "apa yang sedang dan akan dikerjakan", atau setelah PRD baru disetujui. Hanya menghasilkan usulan (ROADMAP.draft.md); keputusan prioritas tetap milik pemilik produk. Bukan untuk menulis PRD, user story, atau jadwal Gantt bertanggal.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | product-manager, product-owner · fase define · tipe process |
| Contoh permintaan | Review roadmap bulan ini dari PRD yang ada |
| Dependensi | Folder PRD; ROADMAP.md lama (opsional); git log (opsional) |
| Keterbatasan | Hanya draft usulan; tidak menimpa ROADMAP.md; tanpa tanggal pasti |
| Input | folder PRD; dokumen user story; indeks ADR; ROADMAP.md yang berlaku; git log (opsional) |
| Output | ROADMAP.draft.md, render HTML, ringkasan perubahan, dan handoff |
| Sebelumnya / berikutnya | `product-prd` / `product-prd`, `product-user-story` |
| Tag | `roadmap` `prioritization` `now-next-later` `planning` `portfolio` |
| Versi · status | 2.1.0 · active |
| Verifikasi | statis lulus · evals 3/3 (2026-11-28) |
| Lokasi | [skills/product-roadmap/SKILL.md](skills/product-roadmap/SKILL.md) |

### product-user-story

> Pecah Functional Requirements (FR) sebuah PRD menjadi Epic dan User Story yang lolos INVEST, lengkap dengan acceptance criteria Given/When/Then, prioritas MoSCoW, estimasi indikatif, dependensi, dan matriks keterlacakan FR ke story. Pakai saat user atau agen orkestrator minta "buat user story", "breakdown PRD", "pecah requirement jadi story atau backlog", "tulis acceptance criteria", menyiapkan backlog sprint dari PRD, atau menyinkronkan story setelah PRD berubah versi. Bukan untuk menulis PRD (pakai product-prd), desain teknis atau ADR, maupun task teknis implementasi.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | product-owner, product-manager, business-analyst, qa-engineer · fase define · tipe process |
| Contoh permintaan | Pecah PRD docs/prd/cuti.md jadi user story untuk sprint |
| Dependensi | PRD dengan FR ber-ID (ideal dari product-prd); opsional doc-html-render |
| Keterbatasan | Estimasi story point hanya indikatif; tidak menggantikan refinement tim |
| Input | path PRD Markdown dengan FR ber-ID; opsional Definition of Done dan skala estimasi tim |
| Output | dokumen user story Markdown (default docs/user-stories/&lt;slug-prd&gt;.md), render HTML, dan handoff |
| Sebelumnya / berikutnya | `product-prd` / `arch-design`, `design-wireframe-spec` |
| Tag | `user-story` `backlog` `acceptance-criteria` `invest` `epic` `traceability` |
| Versi · status | 2.0.1 · active |
| Verifikasi | statis lulus · evals 10/10 (2026-11-28) |
| Lokasi | [skills/product-user-story/SKILL.md](skills/product-user-story/SKILL.md) |

## 6. Domain: design

Wireframe, UX, UI spec.

### design-wireframe-spec

> Susun spesifikasi wireframe dan prototipe layar (teks terstruktur, bukan gambar) untuk screen atau alur baru: tujuan layar, elemen kunci berurutan prioritas visual, empat state wajib (empty, loading, error, success), navigasi, interaksi, validasi data, responsif, aksesibilitas, dan pemetaan ke komponen design system project; opsional mockup HTML statis atau sketsa SVG. Pakai saat user atau agen minta "wireframe", "spesifikasi layar", "prototipe UI", "mockup", "desain screen", "alur layar", "state layar", atau sebelum coding layar yang kompleks atau berisiko membingungkan, walau user tidak menyebut kata "spec". Bukan untuk desain visual final, design system baru, atau implementasi kode.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | designer, product-owner, developer · fase design · tipe process |
| Contoh permintaan | Buatkan wireframe spec layar form pengajuan cuti |
| Dependensi | User story; design system proyek di AGENTS.md; opsional doc-html-render |
| Keterbatasan | Spesifikasi teks + mockup statis, bukan desain visual final |
| Input | nama screen atau alur; user story terkait; design system dan stack UI project |
| Output | docs/wireframe/&lt;screen&gt;.md, render HTML, opsional &lt;screen&gt;.mockup.html, dan handoff |
| Sebelumnya / berikutnya | `product-user-story` / `arch-design`, `dev-ai-assisted-workflow`, `tool-figcraft` |
| Tag | `wireframe` `prototype` `ui-spec` `ux` `screen-states` `mockup` |
| Versi · status | 2.3.1 · active |
| Verifikasi | statis lulus · evals 4/4 (2026-11-28) |
| Lokasi | [skills/design-wireframe-spec/SKILL.md](skills/design-wireframe-spec/SKILL.md) |

## 7. Domain: arch

Arsitektur, ADR, system design, integrasi.

### arch-adr

> Tulis, perbarui status, atau gantikan (supersede) Architecture Decision Record (ADR) untuk keputusan teknis yang mahal dibalik, berdampak ke lebih dari satu modul atau tim, atau kemungkinan dipertanyakan ulang di kemudian hari: konteks, decision drivers, minimal dua opsi nyata dengan pro/kontra, perbandingan, keputusan, konsekuensi, dan cara verifikasi. Pakai saat user atau agen minta "buat ADR", "catat keputusan arsitektur", "kenapa kita pilih X", "bandingkan opsi lalu putuskan", atau mengganti keputusan lama. Bukan untuk dokumen desain arsitektur lengkap (pakai arch-design), PRD, atau keputusan kecil yang mudah dibalik.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | architect, developer · fase design · tipe process |
| Contoh permintaan | Buat ADR memilih Redis Streams atau RabbitMQ untuk antrian notifikasi |
| Dependensi | Folder ADR proyek; konteks PRD/desain (opsional) |
| Keterbatasan | Tidak memutuskan atas nama decider; ADR Accepted tidak diedit, hanya di-supersede |
| Input | pertanyaan atau judul keputusan; konteks (PRD, NFR, desain, batasan); opsi kandidat bila ada; siapa decider |
| Output | docs/decisions/NNNN-&lt;slug&gt;.md, indeks ADR, render HTML, dan handoff |
| Sebelumnya / berikutnya | `arch-design` / `dev-ai-assisted-workflow` |
| Tag | `adr` `architecture-decision` `trade-off` `decision-log` `madr` |
| Versi · status | 2.0.0 · active |
| Verifikasi | statis lulus · evals 7/7 (2026-11-28) |
| Lokasi | [skills/arch-adr/SKILL.md](skills/arch-adr/SKILL.md) |

### arch-design

> Susun dokumen desain arsitektur untuk fitur atau sistem sebelum development: diagram C4 (Context, Container, Component bila perlu), model data dan ERD, integrasi dan ringkasan kontrak API, pemetaan NFR ke solusi, aspek lintas fungsi (security, observability, deployment, migrasi), serta daftar keputusan yang perlu ADR. Pakai saat user atau agen minta "desain arsitektur", "architecture design", "C4 diagram", "ERD", "rancang integrasi", atau setelah PRD dan user story siap dan fitur menyentuh struktur data baru, integrasi eksternal, atau keputusan teknis besar. Bukan untuk mencatat satu keputusan (pakai arch-adr), dokumentasi API detail (doc-api), atau menulis kode.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | architect, developer · fase design · tipe process |
| Contoh permintaan | Buat desain arsitektur aplikasi cuti dari PRD yang sudah approved |
| Dependensi | PRD dan user story; konvensi stack proyek; Mermaid CLI untuk diagram HTML (opsional) |
| Keterbatasan | Tidak menulis kode; keputusan besar dirujuk ke ADR; detail OpenAPI di skill lain |
| Input | PRD (FR, NFR, batasan); user story; dokumen arsitektur yang ada; konvensi stack project |
| Output | docs/architecture/&lt;slug&gt;.md, diagram, render HTML, daftar kandidat ADR, dan handoff |
| Sebelumnya / berikutnya | `product-user-story` / `arch-adr`, `doc-api` |
| Tag | `architecture` `c4` `erd` `data-model` `api-contract` `integration` `nfr` |
| Versi · status | 1.1.0 · active |
| Verifikasi | statis lulus · evals 5/5 (2026-11-28) |
| Lokasi | [skills/arch-design/SKILL.md](skills/arch-design/SKILL.md) |

## 8. Domain: dev

Membaca kode, menulis kode, refactor, debug, code review.

### dev-ai-assisted-workflow

> Alur kerja harian coding dan debug bersama AI: brief fitur, rencana implementasi sebelum kode kompleks, dokumentasi inline (docstring, keputusan teknis, penanda titik kritis), walkthrough mandiri, test, commit, serta debug berbasis root cause dan onboarding ke codebase. Pakai saat membuat fitur baru, memperbaiki bug, atau mulai bekerja di project yang belum dikenal. Bukan untuk menulis PRD/ADR (pakai product-*/arch-*) atau pola desain kode (pakai dev-code-patterns).

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, lead-agent · fase build · tipe process |
| Contoh permintaan | Tambahkan fitur export CSV di modul laporan |
| Dependensi | Git; perintah test proyek |
| Keterbatasan | Tidak menentukan stack; konvensi proyek menang bila berbeda |
| Input | brief fitur atau laporan bug; konvensi proyek (AGENTS.md) |
| Output | rencana implementasi, kode terdokumentasi, test, commit, catatan root cause |
| Sebelumnya / berikutnya | - / `doc-module`, `qa-quality-gate` |
| Tag | `coding` `debug` `workflow` `inline-docs` `onboarding` `implementation-plan` |
| Versi · status | 1.0.0 · active |
| Verifikasi | statis lulus · evals 4/4 (2026-11-28) |
| Lokasi | [skills/dev-ai-assisted-workflow/SKILL.md](skills/dev-ai-assisted-workflow/SKILL.md) |

### dev-ai-cli-integration

> Panduan menyambungkan aplikasi, UI, atau script ke AI CLI (Claude Code, Codex, Gemini CLI) yang dijalankan sebagai subprocess non-interaktif: memilih CLI vs SDK/API, menyusun perintah dengan hak minimum, mematok model lewat config, menjalankan sebagai job latar belakang dengan timeout, mem-parse output JSON dengan aman, memvalidasi hasil edit AI, dan mencatat model di setiap hasil. Pakai saat user bilang "panggil Claude CLI dari aplikasi saya", "tombol AI di UI lokal", "jalankan claude -p dari script", "model apa yang dipakai CLI", "samakan model antar mesin", "eval beda-beda hasilnya", atau menulis wrapper AI CLI. Bukan untuk fitur AI di server multi-user (pakai SDK/API dengan key server), bukan untuk memakai Claude Code secara interaktif, dan bukan untuk menulis prompt atau skill.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, architect · fase build · tipe process |
| Contoh permintaan | Tambahkan tombol Saran skenario di UI lokal saya yang memanggil Claude CLI, aman dan jalan di Windows |
| Dependensi | Salah satu AI CLI terpasang dan sudah login; Python 3.9+ untuk skrip contoh (scripts/ai_cli.py) |
| Keterbatasan | Tidak menulis prompt domain; tidak mengelola kredensial atau biaya akun; flag CLI berubah antar versi sehingga selalu cek --help; contoh kode berbahasa Python |
| Input | kebutuhan integrasi (apa yang AI kerjakan, siapa penggunanya, OS, CLI yang tersedia); kode atau repo sasaran bila ada |
| Output | wrapper pemanggil AI CLI (deteksi, perintah, job, parse), entri konfigurasi model, aturan hak minimum, rencana verifikasi, handoff |
| Sebelumnya / berikutnya | - / `sec-baseline`, `qa-quality-gate` |
| Tag | `ai-cli` `subprocess` `headless` `model-pinning` `automation` `least-privilege` |
| Versi · status | 1.0.1 · draft |
| Verifikasi | statis BELUM lulus · evals 15/15 (2026-11-29) |
| Lokasi | [skills/dev-ai-cli-integration/SKILL.md](skills/dev-ai-cli-integration/SKILL.md) |

### dev-code-patterns

> Tujuh pola kode yang mengurangi kejutan bagi pembaca berikutnya: guard clause, nama bermakna bisnis, boundary untuk data eksternal, invalid state sulit terjadi, keputusan dipisah dari aksi, error yang berguna, dan diff kecil. Pakai saat menulis atau me-review kode, menyusun rencana implementasi, atau saat user meminta kode "lebih rapi", "lebih senior", atau "mudah dirawat". Contoh memakai Python; prinsipnya berlaku lintas bahasa.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, architect · fase build · tipe process |
| Contoh permintaan | Review fungsi refund ini dengan 7 pola kode |
| Dependensi | - |
| Keterbatasan | Bukan aturan framework; overkill untuk prototipe sekali pakai (sebutkan trade-off) |
| Input | kode atau rencana implementasi |
| Output | kode/rencana yang mengikuti 7 pola; temuan review |
| Sebelumnya / berikutnya | - / `dev-refactor-large-files` |
| Tag | `clean-code` `code-review` `patterns` `maintainability` `refactoring` |
| Versi · status | 1.0.0 · active |
| Verifikasi | statis lulus · evals 3/3 (2026-11-28) |
| Lokasi | [skills/dev-code-patterns/SKILL.md](skills/dev-code-patterns/SKILL.md) |

### dev-refactor-large-files

> Pecah file kode yang terlalu gemuk (banyak tanggung jawab, sulit dinavigasi/dites) menjadi modul atau package per fitur tanpa mengubah perilaku, dengan rencana dan backup yang dikonfirmasi, test sebelum dan sesudah, re-export agar API publik tetap, serta peta kode (CODE_MAP.md) fitur → file. Pakai saat user meminta "pecah file ini", "rapikan views/services yang terlalu besar", saat file melewati ambang ukuran, atau sebelum menambah fitur ke file yang sudah gemuk. Detail Django (views, services, models, admin) ada di references.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, architect · fase build · tipe process |
| Contoh permintaan | Pecah services.py app reimbursement yang sudah 1000 baris |
| Dependensi | Test otomatis yang mencakup perilaku file; Git |
| Keterbatasan | Refactor struktural saja; perubahan perilaku dikerjakan di commit terpisah |
| Input | file gemuk dan test-nya |
| Output | package per fitur, re-export, CODE_MAP.md, commit refactor terpisah |
| Sebelumnya / berikutnya | - / `doc-module` |
| Tag | `refactoring` `modularization` `code-map` `large-files` `package-structure` |
| Versi · status | 1.0.0 · active |
| Verifikasi | statis lulus · evals 3/3 (2026-11-28) |
| Lokasi | [skills/dev-refactor-large-files/SKILL.md](skills/dev-refactor-large-files/SKILL.md) |

## 9. Domain: qa

Strategi test, quality gate, UAT.

### qa-quality-gate

> Gerbang mutu generik: Definition of Ready (boleh mulai development) dan Definition of Done (boleh ditandai selesai/rilis), checklist kualitas kode dan dokumentasi, serta aturan kapan artefak boleh disederhanakan. Pakai sebelum mulai mengerjakan story, sebelum menyatakan fitur selesai atau siap rilis, saat user bertanya "sudah boleh mulai?", "sudah selesai?", atau "siap rilis?". Hasilnya laporan lulus/gagal per butir dengan bukti. Untuk proyek RAKIT pakai gerbang G1–G3 di tool-rakit.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, qa-engineer, product-manager, lead-agent · fase verify · tipe process |
| Contoh permintaan | Cek Definition of Done untuk fitur export CSV |
| Dependensi | Perintah test/lint proyek |
| Keterbatasan | Tidak menjalankan UAT atau rilis; tidak meluluskan butir tanpa bukti |
| Input | PRD, user story, kode, hasil test, dokumentasi |
| Output | laporan gerbang (lulus/gagal + bukti + tindak lanjut) |
| Sebelumnya / berikutnya | - / `qa-uat-release`, `ops-release` |
| Tag | `quality-gate` `definition-of-ready` `definition-of-done` `checklist` `release-readiness` |
| Versi · status | 1.0.0 · active |
| Verifikasi | statis lulus · evals 3/3 (2026-11-28) |
| Lokasi | [skills/qa-quality-gate/SKILL.md](skills/qa-quality-gate/SKILL.md) |

### qa-uat-release

> Susun rencana pengujian dan UAT: struktur test (unit, integrasi, E2E), checklist UAT dari acceptance criteria yang dijalankan sebagai pengguna, skenario negatif, data uji dummy, serta laporan hasil UAT sebelum rilis. Pakai saat fitur siap diuji, mendekati rilis, atau saat user meminta test plan, checklist UAT, atau skenario E2E. Bukan untuk versi dan changelog (pakai ops-release); untuk proyek RAKIT pakai tool-rakit-uat.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | qa-engineer, developer, product-manager · fase verify · tipe process |
| Contoh permintaan | Buat checklist UAT untuk rilis 1.3 |
| Dependensi | Lingkungan staging; runner E2E (opsional, mis. Playwright) |
| Keterbatasan | Tidak menggantikan pengujian oleh pengguna nyata; tidak memakai data produksi |
| Input | user story + acceptance criteria; build di staging |
| Output | docs/uat/&lt;versi-atau-fitur&gt;.md (rencana + hasil), skenario E2E opsional |
| Sebelumnya / berikutnya | `product-user-story` / `ops-release` |
| Tag | `uat` `test-plan` `e2e` `acceptance-testing` `qa` |
| Versi · status | 1.0.0 · active |
| Verifikasi | statis lulus · evals 4/4 (2026-11-28) |
| Lokasi | [skills/qa-uat-release/SKILL.md](skills/qa-uat-release/SKILL.md) |

## 10. Domain: ops

Deploy, release, infrastruktur, observability, incident.

### ops-deploy-vps

> Panduan deploy aplikasi Django ke VPS: memilih jalur (bare-metal + systemd, container Compose, Kubernetes ringan), setup server yang aman, Gunicorn, Celery worker dan beat, Nginx dengan SSL, load balancing multi-VPS, script deploy, checklist keamanan, dan rollback. Pakai saat menyiapkan server baru, deploy atau redeploy, menulis unit systemd atau konfigurasi Nginx, atau memilih strategi deployment. Perintah ber-hak admin selalu dikonfirmasi ke user sebelum dijalankan.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | devops, developer · fase release · tipe process |
| Contoh permintaan | Siapkan deploy aplikasi Django ke VPS Ubuntu baru dengan Nginx dan SSL |
| Dependensi | Akses SSH ke server, domain, aplikasi Django siap rilis; konfirmasi user untuk perintah sudo |
| Keterbatasan | Fokus VPS + systemd/Compose; Kubernetes hanya ringkas; tidak mengelola DNS/cloud provider |
| Input | aplikasi siap rilis, akses server, domain |
| Output | server terkonfigurasi, service berjalan, langkah rollback |
| Sebelumnya / berikutnya | - / - |
| Tag | `deploy` `vps` `systemd` `nginx` `gunicorn` `ssl` `docker` `kubernetes` |
| Versi · status | 2.0.1 · active |
| Verifikasi | statis lulus · evals 5/5 (2026-11-28) |
| Lokasi | [skills/ops-deploy-vps/SKILL.md](skills/ops-deploy-vps/SKILL.md) |

### ops-release

> Tutup pekerjaan menjadi rilis yang tercatat: tentukan kenaikan versi SemVer dari isi perubahan, perbarui file versi, tulis CHANGELOG (Keep a Changelog) dan catatan rilis, sinkronkan dokumentasi terdampak, dan siapkan tag. Pakai saat fitur/perbaikan selesai dan akan dirilis, saat user meminta "naikkan versi", "update changelog", "buat release notes", atau "siapkan rilis". Tidak melakukan deploy (pakai skill deploy proyek, mis. ops-deploy-vps) dan tidak push/tag tanpa persetujuan.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, devops, lead-agent · fase release · tipe process |
| Contoh permintaan | Siapkan rilis untuk fitur export CSV |
| Dependensi | Git |
| Keterbatasan | Tidak deploy; tidak membuat tag/push tanpa persetujuan user |
| Input | daftar perubahan sejak rilis terakhir (commit, PR, tiket) |
| Output | versi baru di file versi, CHANGELOG.md, catatan rilis, usulan tag |
| Sebelumnya / berikutnya | `qa-quality-gate` / `ops-deploy-vps` |
| Tag | `semver` `changelog` `release-notes` `versioning` `tag` |
| Versi · status | 1.0.0 · active |
| Verifikasi | statis lulus · evals 4/4 (2026-11-28) |
| Lokasi | [skills/ops-release/SKILL.md](skills/ops-release/SKILL.md) |

## 11. Domain: sec

Security review, threat model, hardening.

### sec-baseline

> Baseline keamanan aplikasi web/API untuk desain dan review: manajemen rahasia, kontrol akses per data (tenancy, cegah IDOR), validasi dan escaping output (XSS), CSRF, enkripsi data sensitif saat disimpan, audit log untuk akses penting, logging aman, dan dependensi. Pakai saat mendesain fitur yang menyimpan data sensitif atau pribadi, membuat endpoint, me-review keamanan kode, atau sebelum rilis. Bukan pengganti audit keamanan profesional atau threat model formal; hardening server ada di ops-deploy-vps.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, architect, qa-engineer · fase design · tipe knowledge |
| Contoh permintaan | Review keamanan endpoint download dokumen karyawan |
| Dependensi | - |
| Keterbatasan | Contoh memakai Python/Django; tidak mencakup keamanan mobile/infra secara mendalam |
| Input | desain fitur atau kode |
| Output | keputusan desain aman; temuan review dengan tingkat keparahan dan perbaikan |
| Sebelumnya / berikutnya | - / `qa-quality-gate` |
| Tag | `security` `owasp` `idor` `xss` `csrf` `secrets` `encryption` `audit-log` |
| Versi · status | 1.0.0 · active |
| Verifikasi | statis lulus · tanpa test case |
| Lokasi | [skills/sec-baseline/SKILL.md](skills/sec-baseline/SKILL.md) |

## 12. Domain: doc

Dokumentasi modul, API, runbook.

### doc-api

> Dokumentasikan API HTTP secara API-first dengan OpenAPI 3: kontrak endpoint (path, method, parameter, request/response schema, kode status, error, autentikasi, contoh), konsistensi dengan kode, dan publikasi (Swagger UI/Redoc). Pakai saat membuat atau mengubah endpoint, saat user meminta dokumentasi API/Swagger/OpenAPI, atau sebelum API dipakai pihak lain. Generator per framework (drf-spectacular, FastAPI, dll.) ada di references. Bukan untuk dokumentasi alur modul internal (pakai doc-module).

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, architect · fase design · tipe process |
| Contoh permintaan | Buatkan dokumentasi OpenAPI untuk endpoint refund |
| Dependensi | Generator OpenAPI sesuai framework (opsional) |
| Keterbatasan | Tidak mencakup API non-HTTP (gRPC, GraphQL) selain catatan singkat |
| Input | desain endpoint atau kode API |
| Output | spesifikasi OpenAPI (YAML/JSON) dan/atau anotasi di kode; halaman dokumentasi |
| Sebelumnya / berikutnya | - / `doc-module` |
| Tag | `api` `openapi` `swagger` `contract` `documentation` `api-first` |
| Versi · status | 1.0.1 · active |
| Verifikasi | statis lulus · evals 4/4 (2026-11-28) |
| Lokasi | [skills/doc-api/SKILL.md](skills/doc-api/SKILL.md) |

### doc-html-render

> Render dokumen Markdown (PRD, user story, ADR, laporan, spesifikasi, catatan teknis) menjadi satu file HTML mandiri yang nyaman dibaca dan dibagikan: sidebar daftar isi otomatis (bab dan sub bab), tombol hamburger di dekat logo, tema terang/gelap, perbesar/perkecil huruf, layar penuh, dan cetak. Mendukung tema visual organisasi (mis. Dasa UI v2) lewat konfigurasi per project, ilustrasi SVG animasi, dan diagram Mermaid. Pakai setiap kali skill lain selesai menghasilkan dokumen untuk dibaca manusia, atau saat user minta dokumen "versi HTML", "bisa dibuka di browser", "rapi untuk dibagikan atau dicetak". Bukan untuk membangun website atau aplikasi web.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | tech-writer, product-manager, product-owner, architect, developer · fase any · tipe tool |
| Contoh permintaan | Jadikan docs/prd/cuti.md versi HTML yang bisa dicetak |
| Dependensi | Python 3.9+ dan paket markdown; Mermaid CLI (opsional); file .doc-html-render.yaml (opsional) |
| Keterbatasan | Bukan pembuat website; font web butuh internet; diagram Mermaid butuh mmdc |
| Input | satu atau lebih file Markdown; opsional .doc-html-render.yaml di project |
| Output | file .html mandiri di samping file .md |
| Sebelumnya / berikutnya | - / - |
| Tag | `html` `render` `output-format` `toc` `dark-mode` `print` `theme` `svg` `mermaid` |
| Versi · status | 1.2.0 · active |
| Verifikasi | statis lulus · evals 7/7 (2026-11-28) |
| Lokasi | [skills/doc-html-render/SKILL.md](skills/doc-html-render/SKILL.md) |

### doc-module

> Buat atau perbarui dokumentasi modul/fitur di docs/modules/NAMA-MODUL.md dari kode yang benar-benar ada: entry point, alur data, logika bisnis, data yang terpengaruh, penanganan input tidak valid, cara test manual, keputusan teknis, limitasi, dan dependensi. Pakai setelah fitur selesai atau berubah signifikan, saat user meminta "dokumentasikan modul ini", atau untuk dokumentasi retroaktif kode lama. Bukan untuk dokumentasi API publik (pakai doc-api) atau keputusan arsitektur (pakai arch-adr).

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, architect, lead-agent · fase build · tipe process |
| Contoh permintaan | Dokumentasikan modul pengajuan cuti |
| Dependensi | doc-html-render (opsional, untuk HTML) |
| Keterbatasan | Hanya mendokumentasikan kode yang ada; tidak menebak perilaku yang tidak terlihat di kode |
| Input | kode modul; PRD/user story terkait (opsional) |
| Output | docs/modules/&lt;modul&gt;.md (+ HTML) |
| Sebelumnya / berikutnya | - / `qa-quality-gate` |
| Tag | `documentation` `module` `walkthrough` `retroactive-docs` `definition-of-done` |
| Versi · status | 1.0.0 · active |
| Verifikasi | statis lulus · evals 4/4 (2026-11-28) |
| Lokasi | [skills/doc-module/SKILL.md](skills/doc-module/SKILL.md) |

### doc-project-status

> Buat dan perbarui STATUS.md: ringkasan kondisi proyek yang dibaca manusia dan agen di awal sesi (metadata, progres, fokus, perubahan terbaru, tugas berikutnya, blocker, keputusan, masalah, risiko, milestone, kesehatan). Pakai saat user meminta "update status proyek", "catat progres", "buat STATUS.md", di akhir sesi kerja panjang untuk serah terima, atau di awal sesi untuk membaca kondisi terakhir. Bukan pengganti papan tiket, roadmap (product-roadmap), atau changelog (ops-release).

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, product-manager, lead-agent · fase any · tipe process |
| Contoh permintaan | Update STATUS.md setelah sesi hari ini |
| Dependensi | doc-html-render (opsional) |
| Keterbatasan | Hanya mencatat fakta yang ada di repo atau dinyatakan user; tidak mengarang progres |
| Input | STATUS.md lama (bila ada), TASKS/tiket, git log, catatan user |
| Output | STATUS.md (+ HTML opsional) |
| Sebelumnya / berikutnya | - / - |
| Tag | `status` `progress` `handoff` `session-summary` `project-health` |
| Versi · status | 1.0.0 · active |
| Verifikasi | statis lulus · evals 4/4 (2026-11-28) |
| Lokasi | [skills/doc-project-status/SKILL.md](skills/doc-project-status/SKILL.md) |

## 13. Domain: stack

Pengetahuan teknologi spesifik (framework, library, database).

### stack-alpinejs

> Konvensi Alpine.js untuk interaktivitas sisi klien yang ringan di template server-side (Django, Laravel, Rails): state lokal UI (dropdown, tab, toggle, validasi ringan) dengan x-data, x-show, x-cloak, komponen dalam fungsi, dan kombinasi dengan HTMX. Pakai saat membuat interaksi UI kecil di halaman server-rendered atau saat user menyebut Alpine.js. Data dan submit form ke server tetap lewat HTMX/form biasa; modal dan toast mengikuti design system proyek (mis. stack-dasa-ui).

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, designer · fase build · tipe knowledge |
| Contoh permintaan | Buat tab sederhana di halaman profil |
| Dependensi | Alpine.js 3.x |
| Keterbatasan | Bukan untuk state aplikasi kompleks atau SPA |
| Input | template HTML |
| Output | komponen Alpine.js sesuai konvensi |
| Sebelumnya / berikutnya | - / - |
| Tag | `alpinejs` `frontend` `interactivity` `htmx` `server-rendered` |
| Versi · status | 1.0.0 · active |
| Verifikasi | statis lulus · tanpa test case |
| Lokasi | [skills/stack-alpinejs/SKILL.md](skills/stack-alpinejs/SKILL.md) |

### stack-celery

> Panduan Celery 5 untuk background task di Django: setup, pemisahan queue dan worker, retry dengan backoff, idempotensi, Celery Beat, canvas (chain, group, chord), arsitektur worker multi-node, dan monitoring. Pakai saat menulis atau meninjau task asynchronous, job terjadwal, antrian, atau worker, dan saat proses berat (crawling, ekspor, AI inference, webhook) perlu dipindah dari request. Bukan untuk desain antrian lintas sistem tanpa Celery.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, devops · fase build · tipe knowledge |
| Contoh permintaan | Pindahkan ekspor laporan Excel ke background task dengan retry |
| Dependensi | Celery 5 + Redis/RabbitMQ; django-celery-beat untuk jadwal |
| Keterbatasan | Tidak membahas orkestrasi antrian lintas sistem non-Celery |
| Input | kode Django dan kebutuhan proses latar belakang |
| Output | task, konfigurasi queue/worker/beat, dan test |
| Sebelumnya / berikutnya | - / - |
| Tag | `celery` `background-task` `queue` `retry` `idempotency` `celery-beat` `django` |
| Versi · status | 2.0.1 · active |
| Verifikasi | statis lulus · tanpa test case |
| Lokasi | [skills/stack-celery/SKILL.md](skills/stack-celery/SKILL.md) |

### stack-dasa-ui

> Panduan design system Dasa UI v2 (open source, MIT) untuk membangun dan meninjau UI web: setup tanpa bundler, tema terang/gelap, palet, profil perangkat, app shell dengan sidebar, form yang tidak melebar dan tidak "telanjang", tombol, alert, toast, dialog, tabel, empty state, ikon, aturan aksesibilitas, integrasi Django-Cotton/HTMX, dan protokol A2UI untuk UI yang dibuat agen AI. Pakai saat proyek memakai Dasa UI, user menyebut Dasa UI, ui.dasa.my.id, kelas seperti btn--cta, field, app-shell, atau meminta membuat halaman, form, dashboard, atau komponen dengan gaya Dasa. Bukan untuk proyek dengan design system lain.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, designer · fase build · tipe knowledge |
| Contoh permintaan | Buatkan halaman login dan dashboard dengan Dasa UI v2, form tidak boleh melebar |
| Dependensi | Folder v2/ Dasa UI (styles.css, dasa-ui.js, icons.svg) dari github.com/DasaApp/ui; opsional runtime A2UI |
| Keterbatasan | Hanya Dasa UI v2 (v1 untuk proyek lama); atribut JS yang tidak terdokumentasi harus dicek di dasa-ui.js, bukan ditebak |
| Input | template HTML/Django proyek; kebutuhan layar atau komponen |
| Output | markup dan template sesuai kelas, token, dan aturan Dasa UI v2 |
| Sebelumnya / berikutnya | - / `design-wireframe-spec` |
| Tag | `dasa-ui` `design-system` `css` `forms` `app-shell` `accessibility` `a2ui` |
| Versi · status | 1.0.0 · active |
| Verifikasi | statis lulus · evals 7/7 (2026-11-28) |
| Lokasi | [skills/stack-dasa-ui/SKILL.md](skills/stack-dasa-ui/SKILL.md) |

### stack-django

> Panduan Django 5 untuk aplikasi web server-rendered: struktur project dan app (folder per objek), abstract base model, view dengan pola HTMX, service dan selector layer, form, URL, template, settings berlapis, keamanan, dan isolasi multi-tenant. Pakai saat membuat atau mengubah kode Django (model, view, form, URL, settings, app baru) atau meninjau struktur project Django. Bukan untuk endpoint REST (pakai stack-drf) atau background task (stack-celery).

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, architect · fase build · tipe knowledge |
| Contoh permintaan | Tambahkan app articles dengan model, service layer, dan view HTMX |
| Dependensi | Proyek Django 5 |
| Keterbatasan | Spesifik Django server-rendered; API REST di stack-drf, task di stack-celery |
| Input | project Django dan fitur yang dikerjakan |
| Output | kode Django sesuai pola, dengan test |
| Sebelumnya / berikutnya | - / - |
| Tag | `django` `python` `service-layer` `htmx` `project-structure` `multi-tenant` |
| Versi · status | 2.0.0 · active |
| Verifikasi | statis lulus · tanpa test case |
| Lokasi | [skills/stack-django/SKILL.md](skills/stack-django/SKILL.md) |

### stack-django-cotton

> Panduan komponen template Django-Cotton: struktur direktori, penamaan, c-vars, proxy attrs untuk atribut HTMX, slot, pola layout, render_component sebagai partial HTMX, komponen standar di atas design system, serta do dan don't. Pakai saat membuat, merapikan, atau meninjau komponen UI di template Django, layout halaman, atau partial HTMX berbasis Cotton.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, designer · fase build · tipe knowledge |
| Contoh permintaan | Buat komponen Cotton tombol dan modal yang meneruskan atribut hx-* |
| Dependensi | django-cotton 2 + design system proyek |
| Keterbatasan | Hanya template server-side Django |
| Input | template Django dan design system proyek |
| Output | komponen Cotton dan layout |
| Sebelumnya / berikutnya | - / - |
| Tag | `django-cotton` `components` `templates` `htmx` `design-system` |
| Versi · status | 2.1.0 · active |
| Verifikasi | statis lulus · tanpa test case |
| Lokasi | [skills/stack-django-cotton/SKILL.md](skills/stack-django-cotton/SKILL.md) |

### stack-drf

> Panduan Django REST Framework: konfigurasi, struktur API per app, serializer, APIView dan ViewSet, envelope response standar, permission dan isolasi tenant, routing, testing endpoint, dan dokumentasi OpenAPI. Pakai saat membuat atau meninjau endpoint API Django, autentikasi token, atau format response API. Bukan untuk view HTML/HTMX (pakai stack-django).

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, architect · fase build · tipe knowledge |
| Contoh permintaan | Buat endpoint API token personal dengan envelope response standar |
| Dependensi | Django + djangorestframework |
| Keterbatasan | Asumsi UI First; proyek API First perlu penyesuaian lewat ADR |
| Input | kebutuhan endpoint API dan model terkait |
| Output | serializer, view, URL, permission, dan test API |
| Sebelumnya / berikutnya | - / - |
| Tag | `drf` `rest-api` `serializer` `token-auth` `response-envelope` `multi-tenant` |
| Versi · status | 2.0.0 · active |
| Verifikasi | statis lulus · tanpa test case |
| Lokasi | [skills/stack-drf/SKILL.md](skills/stack-drf/SKILL.md) |

### stack-flutter

> Konvensi arsitektur dan workflow project Flutter/Dart: struktur feature- first, state management Riverpod, routing GoRouter, pola widget, integrasi native (platform channel), theme dan design token, testing, error handling, dokumentasi inline, performa, dependensi, commit, quality gate, dan CI. Pakai saat workspace berisi pubspec.yaml, saat membuat atau me-review fitur Flutter, atau saat user bertanya cara menyusun kode Flutter. Bila proyek memakai state management atau router lain, konvensi proyek menang.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer · fase build · tipe knowledge |
| Contoh permintaan | Tambahkan fitur pengaturan notifikasi di aplikasi Flutter |
| Dependensi | Flutter 3.x, Dart 3.x; Riverpod dan GoRouter (default) |
| Keterbatasan | Default Riverpod + GoRouter; versi library berubah cepat, cek dokumentasi terbaru (tool-context7) |
| Input | workspace Flutter (pubspec.yaml) |
| Output | kode, test, dan struktur sesuai konvensi |
| Sebelumnya / berikutnya | - / - |
| Tag | `flutter` `dart` `riverpod` `gorouter` `mobile` `testing` |
| Versi · status | 1.0.0 · active |
| Verifikasi | statis lulus · tanpa test case |
| Lokasi | [skills/stack-flutter/SKILL.md](skills/stack-flutter/SKILL.md) |

### stack-htmx

> Panduan HTMX 2 dengan Django: atribut inti, swap, trigger, pola CRUD, live search, infinite scroll, modal, validasi real-time, response header dari server, loading state, CSRF, event, toast, dan out-of-band swap. Pakai saat menambahkan interaktivitas tanpa SPA, partial update, atau meninjau kode dengan atribut hx-*. Bukan untuk aplikasi SPA berbasis JSON.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer · fase build · tipe knowledge |
| Contoh permintaan | Buat live search daftar karyawan dengan HTMX |
| Dependensi | HTMX 2 + django-htmx |
| Keterbatasan | Bukan untuk SPA berbasis JSON |
| Input | view dan template Django |
| Output | view yang mengembalikan fragment HTML dan template hx-* |
| Sebelumnya / berikutnya | - / - |
| Tag | `htmx` `hypermedia` `partial-update` `django` `interactivity` |
| Versi · status | 2.0.0 · active |
| Verifikasi | statis lulus · tanpa test case |
| Lokasi | [skills/stack-htmx/SKILL.md](skills/stack-htmx/SKILL.md) |

### stack-minio

> Panduan MinIO/S3 dengan Django: setup, STORAGES dengan django-storages, model file, upload lewat service layer, presigned URL untuk file privat, bucket policy, penyimpanan snapshot berkala dengan retensi, backup database ke object storage, dan enkripsi kredensial per tenant. Pakai saat menyimpan, mengunggah, atau mengunduh file, mengatur bucket, atau memberi akses sementara ke file privat.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, devops · fase build · tipe knowledge |
| Contoh permintaan | Simpan lampiran cuti di MinIO privat dan beri link unduh sementara |
| Dependensi | MinIO/S3 + django-storages + boto3 |
| Keterbatasan | Bukan panduan administrasi cluster MinIO |
| Input | kebutuhan penyimpanan file |
| Output | konfigurasi storage, service upload/download, kebijakan bucket |
| Sebelumnya / berikutnya | - / - |
| Tag | `minio` `s3` `object-storage` `presigned-url` `django-storages` `backup` |
| Versi · status | 2.0.1 · active |
| Verifikasi | statis lulus · tanpa test case |
| Lokasi | [skills/stack-minio/SKILL.md](skills/stack-minio/SKILL.md) |

### stack-picocss

> Panduan PicoCSS v2 sebagai fondasi CSS berbasis semantic HTML: posisi di stack bersama design system, setup, dark mode, layout, tipografi, navigasi, form, komponen native, kustomisasi variabel, aksesibilitas, serta integrasi dengan HTMX dan template Django. Pakai saat menulis atau meninjau HTML/template yang distyling PicoCSS.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, designer · fase build · tipe knowledge |
| Contoh permintaan | Rapikan template form pendaftaran memakai PicoCSS |
| Dependensi | PicoCSS v2 |
| Keterbatasan | Tidak menyediakan komponen kompleks; padukan dengan design system proyek |
| Input | template HTML |
| Output | markup semantik yang memanfaatkan PicoCSS |
| Sebelumnya / berikutnya | - / - |
| Tag | `picocss` `css` `semantic-html` `dark-mode` `forms` `accessibility` |
| Versi · status | 2.0.1 · active |
| Verifikasi | statis lulus · tanpa test case |
| Lokasi | [skills/stack-picocss/SKILL.md](skills/stack-picocss/SKILL.md) |

### stack-postgresql

> Panduan PostgreSQL 16 dengan Django ORM: tipe index dan kapan dipakai, EXPLAIN ANALYZE, diagnosis query lambat, pola query efisien (N+1, select/prefetch_related, keyset pagination, bulk), migrasi aman (index CONCURRENTLY, constraint NOT VALID), desain skema dan constraint, partisi, connection pooling (Django pool atau PgBouncer), konfigurasi server, backup + restore test + PITR, maintenance (autovacuum, pg_stat_statements), dan pgvector. Pakai setiap kali menulis atau me-review query, model, atau migrasi, mendesain tabel, query lambat atau timeout, "kenapa lambat", koneksi habis, menyiapkan backup/restore database, atau fitur similarity search, walau user tidak menyebut "PostgreSQL". Bukan untuk replikasi, HA cluster, atau DBA tingkat lanjut.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, data-engineer, devops · fase build · tipe knowledge |
| Contoh permintaan | Kenapa query daftar transaksi lambat? Ini EXPLAIN ANALYZE-nya |
| Dependensi | PostgreSQL 16 + Django 5.1+ ORM (psycopg 3); pgvector (opsional) |
| Keterbatasan | Bukan panduan DBA penuh (replikasi, HA cluster) |
| Input | model, query, atau masalah performa |
| Output | query, index, migrasi, dan konfigurasi database |
| Sebelumnya / berikutnya | - / - |
| Tag | `postgresql` `index` `query-optimization` `django-orm` `partitioning` `backup` `pgvector` |
| Versi · status | 2.1.0 · active |
| Verifikasi | statis lulus · 3 test case, belum dijalankan |
| Lokasi | [skills/stack-postgresql/SKILL.md](skills/stack-postgresql/SKILL.md) |

### stack-pytest-django

> Konvensi menulis test Django dengan pytest dan pytest-django: lokasi file, fixture di conftest, akses database, factory, test view biasa dan partial HTMX, status 422 untuk validasi form, test aturan bisnis tanpa DB, coverage, dan perintah menjalankan test. Pakai saat menambah fitur atau memperbaiki bug di proyek Django, saat user meminta unit test/test coverage, atau saat menyiapkan konfigurasi pytest. Perintah eksekusi mengikuti konvensi proyek (mis. uv run pytest).

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, qa-engineer · fase build · tipe knowledge |
| Contoh permintaan | Buat test untuk view pengajuan cuti |
| Dependensi | pytest, pytest-django; factory-boy dan pytest-cov (opsional) |
| Keterbatasan | Tidak mencakup test E2E browser (lihat qa-uat-release) |
| Input | kode Django |
| Output | test pytest yang lulus |
| Sebelumnya / berikutnya | - / - |
| Tag | `pytest` `django` `testing` `htmx` `coverage` `fixtures` |
| Versi · status | 1.0.0 · active |
| Verifikasi | statis lulus · tanpa test case |
| Lokasi | [skills/stack-pytest-django/SKILL.md](skills/stack-pytest-django/SKILL.md) |

## 14. Domain: tool

Cara memakai tool / MCP / aplikasi tertentu.

### tool-context7

> Ambil dokumentasi library/framework terbaru dari Context7 (MCP resolve- library-id dan query-docs) sebelum menjawab pertanyaan setup, konfigurasi, API, atau menulis kode yang memakai library, agar tidak bergantung pada pengetahuan training yang mungkin usang. Pakai saat user menyebut library/framework tertentu (React, Next.js, Django, Prisma, dll.), meminta contoh kode library, atau menyebut versi tertentu. Butuh MCP Context7 terpasang; bila tidak ada, sebutkan dan gunakan dokumentasi resmi.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, architect · fase build · tipe tool |
| Contoh permintaan | Bagaimana konfigurasi middleware di Next.js 15? |
| Dependensi | MCP server Context7 (resolve-library-id, query-docs) |
| Keterbatasan | Hanya library yang terindeks Context7; tetap verifikasi untuk versi yang sangat baru |
| Input | pertanyaan tentang library/framework |
| Output | jawaban/kode berdasarkan dokumentasi terkini dengan versi disebut |
| Sebelumnya / berikutnya | - / - |
| Tag | `context7` `mcp` `documentation` `library` `up-to-date-docs` |
| Versi · status | 1.0.0 · active |
| Verifikasi | statis lulus · evals 4/4 (2026-11-28) |
| Lokasi | [skills/tool-context7/SKILL.md](skills/tool-context7/SKILL.md) |

### tool-figcraft

> Pakai aplikasi desain FigCraft lewat server MCP-nya untuk membuat dan merevisi layar, wireframe, komponen, style, dan prototipe langsung di jendela FigCraft: alur spesifikasi ke gambar, aturan auto layout, daftar tool (create_node, batch, screenshot, save_file, export), verifikasi lewat screenshot, simpan dan ekspor, serta batas keamanan (port kontrol lokal, read/write root, tanpa rahasia di teks desain). Pakai saat user minta gambar wireframe atau mockup di FigCraft, menyambungkan FigCraft ke agen AI, atau mengubah spesifikasi layar menjadi desain visual. Spesifikasi tetap di design-wireframe-spec; FigCraft hanya hasil turunannya. Bila tool mcp figcraft tidak tersedia, jelaskan cara menyambung, jangan berpura-pura sudah menggambar.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | designer, developer, product-owner · fase design · tipe tool |
| Contoh permintaan | Gambarkan wireframe layar login di FigCraft dari spesifikasi docs/wireframe/login.md |
| Dependensi | design-wireframe-spec; aplikasi FigCraft desktop dengan server MCP (figcraft-cli mcp) |
| Keterbatasan | Butuh aplikasi FigCraft terpasang dan berjalan di komputer user; nama tool dan perintah bergantung versi FigCraft; hasil visual perlu ditinjau manusia |
| Input | spesifikasi layar (design-wireframe-spec) atau deskripsi layar; FigCraft terbuka dengan port kontrol; server MCP figcraft terhubung |
| Output | desain di dokumen .figcraft, ekspor PNG/SVG/PDF, catatan berkas dan id node untuk ditautkan ke spesifikasi |
| Sebelumnya / berikutnya | `design-wireframe-spec` / `dev-ai-assisted-workflow` |
| Tag | `figcraft` `mcp` `wireframe` `mockup` `auto-layout` `design-tool` |
| Versi · status | 1.1.0 · active |
| Verifikasi | statis lulus · evals 13/13 (2026-11-28) |
| Lokasi | [skills/tool-figcraft/SKILL.md](skills/tool-figcraft/SKILL.md) |

### tool-rakit

> Panduan kerja agen di proyek yang dikelola orkestrator RAKIT: prinsip eksekusi, siklus tiket dari ide sampai rilis, gerbang mutu G1 (spesifikasi), G2 (QA/UAT), G3 (rilis produksi), pemakaian tool MCP rakit_* dan CLI rakit, serta peta perintah ke skill lain. Pakai saat workspace berisi folder .rakit/ atau TASKS.md RAKIT, user menyebut RAKIT, tiket RAKIT, Web Console RAKIT, perintah /rakit, atau saat tool MCP rakit_* tersedia. Bukan untuk proyek tanpa RAKIT; untuk PRD, user story, dan ADR biasa pakai skill product-* dan arch-*.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, lead-agent, product-owner, qa-engineer · fase any · tipe tool |
| Contoh permintaan | Lanjutkan pekerjaan dari RAKIT |
| Dependensi | Orkestrator RAKIT (MCP rakit_* atau CLI rakit) |
| Keterbatasan | Tidak berguna di proyek tanpa RAKIT |
| Input | workspace dengan .rakit/ atau koneksi MCP RAKIT; kunci tiket (opsional) |
| Output | tindakan nyata via MCP/CLI RAKIT, TASKS.md, artefak dokumen sesuai gerbang |
| Sebelumnya / berikutnya | - / `tool-rakit-status`, `tool-rakit-claim-ticket`, `tool-rakit-new-task` |
| Tag | `rakit` `orchestrator` `ticket` `mcp` `quality-gate` `workflow` |
| Versi · status | 2.0.0 · active |
| Verifikasi | statis lulus · evals 3/3 (2026-11-28) |
| Lokasi | [skills/tool-rakit/SKILL.md](skills/tool-rakit/SKILL.md) |

### tool-rakit-ask-human

> Jeda pekerjaan dan eskalasi ke manusia lewat RAKIT: status tiket menjadi NEEDS_HUMAN dan pertanyaan terkirim ke Web Console serta aplikasi mobile pengembang. Pakai saat agen menemukan kebutuhan ambigu, konflik arsitektur, kebutuhan kredensial, perubahan di luar allowed_paths, atau kegagalan sistem eksternal di tiket RAKIT, atau saat user mengetik /rakit-ask-human. Bukan untuk pertanyaan yang bisa dijawab dari dokumen proyek.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, lead-agent · fase any · tipe tool |
| Contoh permintaan | Eskalasi: butuh kredensial API pihak ketiga |
| Dependensi | RAKIT MCP |
| Keterbatasan | Hanya eskalasi; tidak menjawab sendiri |
| Input | blocker dan opsi solusi |
| Output | tiket berstatus NEEDS_HUMAN; pertanyaan terkirim |
| Sebelumnya / berikutnya | `tool-rakit` / - |
| Tag | `rakit` `escalation` `human-in-the-loop` `blocker` |
| Versi · status | 2.0.1 · active |
| Verifikasi | statis lulus · evals 4/4 (2026-11-28) |
| Lokasi | [skills/tool-rakit-ask-human/SKILL.md](skills/tool-rakit-ask-human/SKILL.md) |

### tool-rakit-claim-ticket

> Klaim (lease) tiket dari backlog RAKIT ke workspace lokal, buat .rakit/PROMPT.md, pahami pagar direktori dan acceptance criteria, lalu mulai mengerjakan dengan test. Pakai saat user mengetik /rakit diikuti kunci tiket, /rakit-claim-ticket, atau "kerjakan tiket W-001" di proyek RAKIT. Bukan untuk membuat tiket baru (pakai tool-rakit-new-task).

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, lead-agent · fase build · tipe tool |
| Contoh permintaan | Kerjakan tiket W-001 |
| Dependensi | RAKIT MCP/CLI; kunci tiket |
| Keterbatasan | Tidak memilih tiket sendiri tanpa persetujuan |
| Input | kunci tiket (mis. W-001) |
| Output | .rakit/PROMPT.md, rencana di TASKS.md, mulai implementasi |
| Sebelumnya / berikutnya | `tool-rakit` / `tool-rakit-sync-progress`, `tool-rakit-verify` |
| Tag | `rakit` `ticket` `lease` `tdd` |
| Versi · status | 2.0.1 · active |
| Verifikasi | statis lulus · evals 3/3 (2026-11-28) |
| Lokasi | [skills/tool-rakit-claim-ticket/SKILL.md](skills/tool-rakit-claim-ticket/SKILL.md) |

### tool-rakit-new-task

> Rumuskan tiket atau task baru untuk RAKIT dari ide atau user story: judul, acceptance criteria Given/When/Then, pagar direktori (allowed_paths), to-do di TASKS.md, lalu daftarkan ke backlog RAKIT. Pakai saat user mengetik /rakit-new-task, "buat tiket RAKIT", "daftarkan story ke backlog RAKIT", atau setelah user story siap dikerjakan di proyek RAKIT. Bukan untuk menulis PRD atau user story lengkap (pakai product-prd dan product-user-story).

| Aspek | Keterangan |
|---|---|
| Cocok untuk | product-owner, developer, lead-agent · fase define · tipe tool |
| Contoh permintaan | Daftarkan US-003 ke backlog RAKIT |
| Dependensi | RAKIT CLI (rakit scan); user story (ideal) |
| Keterbatasan | Bukan pengganti PRD atau user story |
| Input | ide atau user story (US-xxx); modul terkait |
| Output | to-do di TASKS.md; draf tiket di backlog RAKIT |
| Sebelumnya / berikutnya | `tool-rakit` / `tool-rakit-claim-ticket` |
| Tag | `rakit` `ticket` `backlog` `acceptance-criteria` |
| Versi · status | 2.0.1 · active |
| Verifikasi | statis lulus · evals 4/4 (2026-11-28) |
| Lokasi | [skills/tool-rakit-new-task/SKILL.md](skills/tool-rakit-new-task/SKILL.md) |

### tool-rakit-release

> Periksa gerbang G3 RAKIT dan siapkan rilis produksi: kelulusan tiket dan audit keamanan, kenaikan versi SemVer, CHANGELOG, dan verifikasi artefak build (wheel, image, APK). Pakai saat user mengetik /rakit-release, minta "siapkan rilis", "bump versi", atau "cek kesiapan produksi" di proyek RAKIT. Bukan untuk deploy server itu sendiri.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, devops, lead-agent · fase release · tipe tool |
| Contoh permintaan | Siapkan rilis 1.4.0 |
| Dependensi | RAKIT; file versi proyek; pipeline build |
| Keterbatasan | Tidak melakukan deploy |
| Input | versi target (opsional); daftar tiket rilis |
| Output | versi naik, CHANGELOG.md, checklist G3 |
| Sebelumnya / berikutnya | `tool-rakit` / - |
| Tag | `rakit` `release` `semver` `changelog` `g3` |
| Versi · status | 2.0.1 · active |
| Verifikasi | statis lulus · evals 4/4 (2026-11-28) |
| Lokasi | [skills/tool-rakit-release/SKILL.md](skills/tool-rakit-release/SKILL.md) |

### tool-rakit-status

> Tampilkan status proyek RAKIT: proyek aktif, koneksi server, tiket yang sedang di-lease, dan progres to-do di TASKS.md beserta langkah berikutnya. Pakai saat user mengetik /rakit-status atau /tool-rakit-status, bertanya "status RAKIT", "tiket apa yang aktif", "progres tiket", atau sebelum melanjutkan pekerjaan di proyek RAKIT. Bukan untuk status proyek tanpa RAKIT.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, lead-agent, product-owner · fase any · tipe tool |
| Contoh permintaan | /tool-rakit-status |
| Dependensi | RAKIT MCP/CLI |
| Keterbatasan | Hanya membaca status |
| Input | workspace RAKIT |
| Output | laporan status ringkas |
| Sebelumnya / berikutnya | `tool-rakit` / - |
| Tag | `rakit` `status` `progress` `ticket` |
| Versi · status | 2.0.1 · active |
| Verifikasi | statis lulus · evals 3/3 (2026-11-28) |
| Lokasi | [skills/tool-rakit-status/SKILL.md](skills/tool-rakit-status/SKILL.md) |

### tool-rakit-sync-progress

> Sinkronkan progres to-do TASKS.md ke server/Web Console RAKIT dengan catatan singkat, setelah menyensor rahasia; bila luring, event masuk antrean lokal yang idempoten. Pakai saat to-do tiket RAKIT selesai, saat user mengetik /rakit-sync-progress, atau meminta "update progres ke RAKIT". Bukan untuk mengubah status tiket ke QA (pakai tool-rakit-verify).

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, lead-agent · fase build · tipe tool |
| Contoh permintaan | Sinkronkan progres tiket ke RAKIT |
| Dependensi | RAKIT MCP/CLI; TASKS.md |
| Keterbatasan | Tidak mengubah status ke QA |
| Input | TASKS.md; catatan progres (opsional) |
| Output | progres tersinkron; ringkasan persentase |
| Sebelumnya / berikutnya | `tool-rakit` / - |
| Tag | `rakit` `progress` `sync` |
| Versi · status | 2.0.1 · active |
| Verifikasi | statis lulus · evals 4/4 (2026-11-28) |
| Lokasi | [skills/tool-rakit-sync-progress/SKILL.md](skills/tool-rakit-sync-progress/SKILL.md) |

### tool-rakit-uat

> Susun rencana User Acceptance Test untuk tiket atau fitur RAKIT dan flow E2E Playwright yang kompatibel dengan Playwright Runner RAKIT (rekaman video sebagai bukti). Pakai saat user mengetik /rakit-uat, minta "rencana UAT", "skenario uji penerimaan", atau "flow E2E" di proyek RAKIT setelah G2. Bukan untuk unit test (bagian implementasi) atau rilis.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | qa-engineer, developer, product-owner · fase verify · tipe tool |
| Contoh permintaan | Susun rencana UAT dan flow E2E fitur cuti |
| Dependensi | Playwright + Playwright Runner RAKIT |
| Keterbatasan | Tidak menggantikan uji manual oleh user bisnis |
| Input | user story + acceptance criteria; tiket |
| Output | docs/uat/&lt;fitur&gt;.md, runners/flows/&lt;fitur&gt;.spec.ts, render HTML |
| Sebelumnya / berikutnya | `tool-rakit` / `tool-rakit-release` |
| Tag | `rakit` `uat` `e2e` `playwright` `g2` |
| Versi · status | 2.0.1 · active |
| Verifikasi | statis lulus · evals 5/5 (2026-11-28) |
| Lokasi | [skills/tool-rakit-uat/SKILL.md](skills/tool-rakit-uat/SKILL.md) |

### tool-rakit-verify

> Jalankan verifikasi lokal gerbang G2 RAKIT: cek to-do TASKS.md, lint, test, coverage, dan rakit verify, lalu ajukan tiket ke QA/UAT dengan laporan hasil. Pakai saat implementasi tiket RAKIT selesai, saat user mengetik /rakit-verify, atau bertanya "siap QA?". Bukan untuk membuat rencana UAT (pakai tool-rakit-uat) atau rilis (tool-rakit-release).

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, qa-engineer, lead-agent · fase verify · tipe tool |
| Contoh permintaan | Tiket W-001 sudah selesai, verifikasi G2 |
| Dependensi | RAKIT CLI; perintah lint/test proyek |
| Keterbatasan | Tidak membuat rencana UAT atau merilis |
| Input | tiket aktif; perintah lint/test proyek |
| Output | hasil verifikasi; tiket berstatus siap QA atau daftar perbaikan |
| Sebelumnya / berikutnya | `tool-rakit` / `tool-rakit-uat` |
| Tag | `rakit` `quality-gate` `g2` `lint` `test` |
| Versi · status | 2.0.1 · active |
| Verifikasi | statis lulus · evals 3/3 (2026-11-28) |
| Lokasi | [skills/tool-rakit-verify/SKILL.md](skills/tool-rakit-verify/SKILL.md) |

## 15. Domain: meta

Skill tentang skill, agen, prompt, dan biaya AI.

### meta-agent-memory

> Kelola memori agen AI: kapan menyimpan, kapan mencari, dan cara menulis catatan memori yang aman dan bisa diaudit. Memilah memori jadi instruksi (skill), fakta terkurasi (file Markdown di git), memori kerja dan log (database), serta recall semantik (pgvector). Mewajibkan scope, status pending sebelum disetujui, sumber, kedaluwarsa, supersedes, dan melarang menyimpan rahasia. Pakai saat agen perlu mengingat keputusan atau fakta lintas sesi, saat user berkata ingat/catat/lupakan ini, saat serah terima antar agen, saat merancang atau memakai memori di Nakhoda atau Lead Agent, atau saat memori terasa usang dan saling bertentangan. Memakai tool memory.* Nakhoda bila ada; bila tidak, folder memory/ berisi file Markdown.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | lead-agent, developer, architect · fase any · tipe meta |
| Contoh permintaan | Kita putuskan pakai PostgreSQL port 5433 di staging, ingat ini untuk sesi berikutnya |
| Dependensi | doc-html-render (opsional); meta-ai-token-strategy (anggaran konteks) |
| Keterbatasan | Tidak menggantikan skill (prosedur) atau dokumen proyek; kualitas recall bergantung pada backend; tidak menyimpan rahasia atau data pribadi sensitif |
| Input | fakta atau keputusan yang perlu diingat; pertanyaan yang butuh konteks lama; folder memory/ atau tool memory.* |
| Output | catatan memori (Markdown atau usulan memory.propose); daftar memori relevan untuk sesi berjalan |
| Sebelumnya / berikutnya | - / `doc-project-status` |
| Tag | `memory` `recall` `handoff` `scope` `pgvector` `audit` `agent` |
| Versi · status | 1.0.0 · active |
| Verifikasi | statis lulus · evals 9/9 (2026-11-28) |
| Lokasi | [skills/meta-agent-memory/SKILL.md](skills/meta-agent-memory/SKILL.md) |

### meta-ai-token-strategy

> Pilih tingkat model/tool AI yang tepat per jenis tugas dan hemat token/biaya: pemetaan tugas ke tier (reasoning berat, draft templated, autocomplete lokal), teknik batching, checkpoint ringkasan untuk berpindah sesi atau tool, pemuatan skill seperlunya, dan menjaga file instruksi tetap ringkas. Pakai saat sesi mulai panjang atau mahal, saat user bertanya model/tool mana yang cocok untuk suatu tugas, atau saat merancang pembagian kerja agen. Tidak merekomendasikan vendor tertentu secara permanen; nama model dibaca dari konfigurasi proyek.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, lead-agent, architect · fase any · tipe meta |
| Contoh permintaan | Sesi ini sudah panjang, buatkan checkpoint untuk dilanjutkan besok |
| Dependensi | - |
| Keterbatasan | Harga dan kemampuan model berubah; pemetaan tier harus ditinjau berkala |
| Input | jenis tugas; daftar model/tool yang tersedia (konfigurasi proyek atau user) |
| Output | rekomendasi tier per tugas; ringkasan checkpoint sesi |
| Sebelumnya / berikutnya | - / - |
| Tag | `tokens` `cost` `model-selection` `context-management` `checkpoint` `efficiency` |
| Versi · status | 1.0.0 · active |
| Verifikasi | statis lulus · evals 3/3 (2026-11-28) |
| Lokasi | [skills/meta-ai-token-strategy/SKILL.md](skills/meta-ai-token-strategy/SKILL.md) |

### meta-developer-profile

> Muat dan terapkan profil developer atau pemilik proyek (peran, stack pilihan, prinsip arsitektur, standar dokumentasi, gaya jawaban, hal yang harus dihindari) agar solusi agen konsisten dengan cara kerjanya; juga membuat atau memperbarui file profil tersebut. Pakai di awal sesi pengembangan, arsitektur, atau dokumentasi ketika ada file profil developer, saat user berkata "ingat preferensi saya", "sesuaikan dengan gaya saya", "perbarui profil developer saya", atau saat memilih stack dan format output tanpa instruksi eksplisit. Bukan pengganti konvensi proyek (AGENTS.md) atau permintaan user saat ini.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, architect, product-owner, lead-agent · fase any · tipe meta |
| Contoh permintaan | Perbarui profil developer saya: stack utama sekarang Django + HTMX |
| Dependensi | File profil developer (~/.agents/developer-profile.md atau docs/DEVELOPER-PROFILE.md) |
| Keterbatasan | Tidak mengarang profil; kalah prioritas dari permintaan user dan konvensi proyek |
| Input | file profil developer (bila ada); jawaban wawancara singkat saat membuat profil |
| Output | keputusan dan jawaban yang selaras profil; file profil baru atau diperbarui |
| Sebelumnya / berikutnya | - / - |
| Tag | `profile` `preferences` `personalization` `context` `onboarding` |
| Versi · status | 2.0.0 · active |
| Verifikasi | statis lulus · evals 4/4 (2026-11-28) |
| Lokasi | [skills/meta-developer-profile/SKILL.md](skills/meta-developer-profile/SKILL.md) |

### meta-skill-library

> Kelola pustaka Agent Skills milik user dari project mana pun lewat CLI pustaka itu (skill_cli.py di $SKILLS_HOME): cari, lihat, buat, ubah, pensiunkan, periksa keamanan, dan pasang ulang skill ke AI agent. Pakai saat user meminta membuat skill baru, memperbaiki atau menambah aturan di skill, menghapus atau mengganti skill, memasang atau menyinkronkan skill, mencari skill yang cocok, atau bertanya skill apa saja yang dimiliki, termasuk saat user sedang bekerja di project lain. Mencegah agen mengedit salinan terpasang di folder agent (mis. ~/.agents/skills, ~/.claude/skills) yang akan tertimpa saat sinkronisasi berikutnya.

| Aspek | Keterangan |
|---|---|
| Cocok untuk | developer, lead-agent, architect, product-manager · fase any · tipe meta |
| Contoh permintaan | Tambahkan aturan aria-label untuk tombol ikon di skill stack-dasa-ui |
| Dependensi | Repo pustaka skill dengan scripts/skill_cli.py; Python 3.9+ dan pyyaml; SKILLS_HOME menunjuk ke repo itu |
| Keterbatasan | Tidak mengubah skill pihak ketiga di vendor/; operasi yang mengubah atau menghapus selalu lewat dry-run dan konfirmasi user |
| Input | permintaan user tentang skill; variabel lingkungan SKILLS_HOME |
| Output | perubahan di repo sumber skill, laporan validasi, rencana dry-run, skill terpasang ulang |
| Sebelumnya / berikutnya | - / - |
| Tag | `skills` `library` `cli` `install` `sync` `retire` `governance` `skills-home` |
| Versi · status | 1.0.0 · active |
| Verifikasi | statis lulus · evals 7/7 (2026-11-28) |
| Lokasi | [skills/meta-skill-library/SKILL.md](skills/meta-skill-library/SKILL.md) |

## 16. Role Agen

| Role | Wajib | Opsional | Tools | Serah terima ke |
|---|---|---|---|---|
| **architect** | `arch-design`, `arch-adr` | `meta-agent-memory`, `doc-api`, `sec-baseline`, `sec-threat-model` _(rencana)_, `meta-ai-token-strategy` | filesystem, web-search, docs, diagram | developer, qa-engineer |
| **content-strategist** | `marketing-trend-research` _(rencana)_, `media-hook-ideation` _(rencana)_ | `doc-html-render` | web-search, social-analytics | scriptwriter |
| **designer** | `design-wireframe-spec` | `tool-figcraft`, `stack-picocss`, `stack-dasa-ui`, `stack-django-cotton`, `media-storyboard` _(rencana)_ | filesystem, image-generation, browser | developer, video-editor |
| **developer** | `dev-ai-assisted-workflow`, `dev-code-patterns` | `meta-agent-memory`, `dev-refactor-large-files`, `doc-module`, `doc-api`, `sec-baseline`, `stack-pytest-django`, `tool-context7`, `meta-skill-library`, `doc-project-status`, `dev-ai-cli-integration` | shell, git, filesystem, test-runner | qa-engineer |
| **devops** | `ops-deploy-vps`, `ops-release` | `stack-postgresql`, `stack-minio`, `stack-celery`, `ops-runbook` _(rencana)_ | shell, ssh, git | lead-agent |
| **lead-agent** | `meta-package-runner` _(rencana)_, `agent-handoff` _(rencana)_, `agent-ask-human` _(rencana)_ | `meta-agent-memory`, `meta-developer-profile`, `meta-skill-library`, `meta-ai-token-strategy`, `doc-project-status`, `qa-quality-gate`, `doc-html-render`, `product-roadmap` | catalog, task-board, filesystem, notification | product-manager, architect, developer, qa-engineer, devops, content-strategist, scriptwriter, video-editor, marketer |
| **marketer** | `marketing-caption-seo` _(rencana)_, `marketing-publish-analytics` _(rencana)_ | `marketing-trend-research` _(rencana)_ | social-scheduler, social-analytics | content-strategist, lead-agent |
| **product-manager** | `product-prd`, `product-user-story` | `product-roadmap`, `design-wireframe-spec` | filesystem, web-search, docs | architect, designer |
| **qa-engineer** | `qa-uat-release`, `qa-quality-gate` | `sec-baseline`, `tool-rakit-verify`, `tool-rakit-uat` | shell, test-runner, browser | devops, lead-agent |
| **scriptwriter** | `media-video-script` _(rencana)_ | `media-hook-ideation` _(rencana)_ | filesystem | video-editor |
| **video-editor** | `media-storyboard` _(rencana)_, `media-voiceover` _(rencana)_, `media-video-editing` _(rencana)_ | `media-content-qa` _(rencana)_ | ffmpeg, image-generation, text-to-speech, filesystem | marketer |

## 17. Skill Eksternal (vendor)

| Skill | Sumber | Versi/ref | Lisensi | Fungsi |
|---|---|---|---|---|
| `baseline-ui` | https://github.com/ibelick/ui-skills (impor dari salinan lokal ~/.agents/skills) | - | MIT (file LICENSE di root repo, dicek 2026-11-28) | Quickly deslop UI code by fixing spacing, hierarchy, typography, and small layout issues. Use when the interface needs a fast cleanup or polish pass. |
| `find-skills` | https://github.com/vercel-labs/skills (impor dari salinan lokal ~/.agents/skills) | - | MIT (README dan LICENSE repo, dicek 2026-11-28) | Helps users discover and install agent skills when they ask questions like "how do I do X", "find a skill for X", "is there a skill that can...", or express int |
| `stitch::code-to-design` | https://github.com/google-labs-code/stitch-skills | - | Apache-2.0 (LICENSE di root repo google-labs-code/stitch-skills, dicek 2026-11-28) | Convert frontend code (Vite, React, Angular, Vue, etc.) to a Stitch Design by chaining static HTML extraction, design system extraction, and file upload. **ALWA |
| `stitch::extract-design-md` | https://github.com/google-labs-code/stitch-skills | - | Apache-2.0 (LICENSE di root repo google-labs-code/stitch-skills, dicek 2026-11-28) | Extract a comprehensive design system (DESIGN.md) directly from frontend source code — React, Vue, Svelte, Angular, plain HTML/CSS, or any web framework. Analyz |
| `stitch::extract-static-html` | https://github.com/google-labs-code/stitch-skills | - | Apache-2.0 (LICENSE di root repo google-labs-code/stitch-skills, dicek 2026-11-28) | Extract self-contained static HTML from a built web application or React components by inlining CSS and images. Use this skill whenever you need to capture a sp |
| `stitch::generate-design` | https://github.com/google-labs-code/stitch-skills | - | Apache-2.0 (LICENSE di root repo google-labs-code/stitch-skills, dicek 2026-11-28) | Generate new screens from text prompts or images, edit existing screens with prompts and design system tokens, and generate design variants using Stitch MCP. In |
| `stitch::manage-design-system` | https://github.com/google-labs-code/stitch-skills | - | Apache-2.0 (LICENSE di root repo google-labs-code/stitch-skills, dicek 2026-11-28) | Manage design systems in Stitch using MCP tools. Includes retrieval of assets, creating/updating design systems in Stitch, and applying them to screens. |
| `stitch::upload-to-stitch` | https://github.com/google-labs-code/stitch-skills | - | Apache-2.0 (LICENSE di root repo google-labs-code/stitch-skills, dicek 2026-11-28) | Upload local assets (images, mockups, extracted HTML, design markdown) to a Stitch project. ALWAYS use this skill when you need to upload visual assets, HTML pa |
| `web-design-guidelines` | https://github.com/vercel-labs/agent-skills (impor dari salinan lokal ~/.agents/skills) | - | MIT (dinyatakan di README repo, dicek 2026-11-28; file LICENSE tidak terlihat) | Review UI code for Web Interface Guidelines compliance. Use when asked to "review my UI", "check accessibility", "audit design", "review UX", or "check my site  |

## 18. Skill Direncanakan

| Skill | Domain | Dibutuhkan oleh |
|---|---|---|
| `agent-ask-human` | agent | paket:fitur-software, paket:video-viral, role:lead-agent |
| `agent-handoff` | agent | paket:fitur-software, paket:video-viral, role:lead-agent |
| `marketing-caption-seo` | marketing | paket:video-viral, role:marketer |
| `marketing-publish-analytics` | marketing | paket:video-viral, role:marketer |
| `marketing-trend-research` | marketing | paket:video-viral, role:content-strategist, role:marketer |
| `media-content-qa` | media | paket:video-viral, role:video-editor |
| `media-hook-ideation` | media | paket:video-viral, role:content-strategist, role:scriptwriter |
| `media-storyboard` | media | paket:video-viral, role:designer, role:video-editor |
| `media-video-editing` | media | paket:video-viral, role:video-editor |
| `media-video-script` | media | paket:video-viral, role:scriptwriter |
| `media-voiceover` | media | paket:video-viral, role:video-editor |
| `meta-package-runner` | meta | paket:fitur-software, paket:video-viral, role:lead-agent |
| `ops-runbook` | ops | role:devops |
| `sec-threat-model` | sec | role:architect |

## 19. Indeks Tag

| Tag | Skill |
|---|---|
| `a2ui` | `stack-dasa-ui` |
| `acceptance-criteria` | `product-user-story`, `tool-rakit-new-task` |
| `acceptance-testing` | `qa-uat-release` |
| `accessibility` | `stack-dasa-ui`, `stack-picocss` |
| `adr` | `arch-adr` |
| `agent` | `meta-agent-memory` |
| `ai-cli` | `dev-ai-cli-integration` |
| `alpinejs` | `stack-alpinejs` |
| `api` | `doc-api` |
| `api-contract` | `arch-design` |
| `api-first` | `doc-api` |
| `app-shell` | `stack-dasa-ui` |
| `architecture` | `arch-design` |
| `architecture-decision` | `arch-adr` |
| `audit` | `meta-agent-memory` |
| `audit-log` | `sec-baseline` |
| `auto-layout` | `tool-figcraft` |
| `automation` | `dev-ai-cli-integration` |
| `background-task` | `stack-celery` |
| `backlog` | `product-user-story`, `tool-rakit-new-task` |
| `backup` | `stack-minio`, `stack-postgresql` |
| `blocker` | `tool-rakit-ask-human` |
| `c4` | `arch-design` |
| `celery` | `stack-celery` |
| `celery-beat` | `stack-celery` |
| `changelog` | `ops-release`, `tool-rakit-release` |
| `checklist` | `qa-quality-gate` |
| `checkpoint` | `meta-ai-token-strategy` |
| `clean-code` | `dev-code-patterns` |
| `cli` | `meta-skill-library` |
| `code-map` | `dev-refactor-large-files` |
| `code-review` | `dev-code-patterns` |
| `coding` | `dev-ai-assisted-workflow` |
| `components` | `stack-django-cotton` |
| `context` | `meta-developer-profile` |
| `context-management` | `meta-ai-token-strategy` |
| `context7` | `tool-context7` |
| `contract` | `doc-api` |
| `cost` | `meta-ai-token-strategy` |
| `coverage` | `stack-pytest-django` |
| `csrf` | `sec-baseline` |
| `css` | `stack-dasa-ui`, `stack-picocss` |
| `dark-mode` | `doc-html-render`, `stack-picocss` |
| `dart` | `stack-flutter` |
| `dasa-ui` | `stack-dasa-ui` |
| `data-model` | `arch-design` |
| `debug` | `dev-ai-assisted-workflow` |
| `decision-log` | `arch-adr` |
| `definition-of-done` | `doc-module`, `qa-quality-gate` |
| `definition-of-ready` | `qa-quality-gate` |
| `deploy` | `ops-deploy-vps` |
| `design-system` | `stack-dasa-ui`, `stack-django-cotton` |
| `design-tool` | `tool-figcraft` |
| `django` | `stack-celery`, `stack-django`, `stack-htmx`, `stack-pytest-django` |
| `django-cotton` | `stack-django-cotton` |
| `django-orm` | `stack-postgresql` |
| `django-storages` | `stack-minio` |
| `docker` | `ops-deploy-vps` |
| `documentation` | `doc-api`, `doc-module`, `tool-context7` |
| `drf` | `stack-drf` |
| `e2e` | `qa-uat-release`, `tool-rakit-uat` |
| `efficiency` | `meta-ai-token-strategy` |
| `encryption` | `sec-baseline` |
| `epic` | `product-user-story` |
| `erd` | `arch-design` |
| `escalation` | `tool-rakit-ask-human` |
| `figcraft` | `tool-figcraft` |
| `fixtures` | `stack-pytest-django` |
| `flutter` | `stack-flutter` |
| `forms` | `stack-dasa-ui`, `stack-picocss` |
| `frontend` | `stack-alpinejs` |
| `g2` | `tool-rakit-uat`, `tool-rakit-verify` |
| `g3` | `tool-rakit-release` |
| `gorouter` | `stack-flutter` |
| `governance` | `meta-skill-library` |
| `gunicorn` | `ops-deploy-vps` |
| `handoff` | `doc-project-status`, `meta-agent-memory` |
| `headless` | `dev-ai-cli-integration` |
| `html` | `doc-html-render` |
| `htmx` | `stack-alpinejs`, `stack-django`, `stack-django-cotton`, `stack-htmx`, `stack-pytest-django` |
| `human-in-the-loop` | `tool-rakit-ask-human` |
| `hypermedia` | `stack-htmx` |
| `idempotency` | `stack-celery` |
| `idor` | `sec-baseline` |
| `implementation-plan` | `dev-ai-assisted-workflow` |
| `index` | `stack-postgresql` |
| `inline-docs` | `dev-ai-assisted-workflow` |
| `install` | `meta-skill-library` |
| `integration` | `arch-design` |
| `interactivity` | `stack-alpinejs`, `stack-htmx` |
| `invest` | `product-user-story` |
| `kubernetes` | `ops-deploy-vps` |
| `large-files` | `dev-refactor-large-files` |
| `lease` | `tool-rakit-claim-ticket` |
| `least-privilege` | `dev-ai-cli-integration` |
| `library` | `meta-skill-library`, `tool-context7` |
| `lint` | `tool-rakit-verify` |
| `madr` | `arch-adr` |
| `maintainability` | `dev-code-patterns` |
| `mcp` | `tool-context7`, `tool-figcraft`, `tool-rakit` |
| `memory` | `meta-agent-memory` |
| `mermaid` | `doc-html-render` |
| `minio` | `stack-minio` |
| `mobile` | `stack-flutter` |
| `mockup` | `design-wireframe-spec`, `tool-figcraft` |
| `model-pinning` | `dev-ai-cli-integration` |
| `model-selection` | `meta-ai-token-strategy` |
| `modularization` | `dev-refactor-large-files` |
| `module` | `doc-module` |
| `multi-tenant` | `stack-django`, `stack-drf` |
| `nfr` | `arch-design` |
| `nginx` | `ops-deploy-vps` |
| `now-next-later` | `product-roadmap` |
| `object-storage` | `stack-minio` |
| `onboarding` | `dev-ai-assisted-workflow`, `meta-developer-profile` |
| `openapi` | `doc-api` |
| `orchestrator` | `tool-rakit` |
| `output-format` | `doc-html-render` |
| `owasp` | `sec-baseline` |
| `package-structure` | `dev-refactor-large-files` |
| `partial-update` | `stack-htmx` |
| `partitioning` | `stack-postgresql` |
| `patterns` | `dev-code-patterns` |
| `personalization` | `meta-developer-profile` |
| `pgvector` | `meta-agent-memory`, `stack-postgresql` |
| `picocss` | `stack-picocss` |
| `planning` | `product-roadmap` |
| `playwright` | `tool-rakit-uat` |
| `portfolio` | `product-roadmap` |
| `postgresql` | `stack-postgresql` |
| `prd` | `product-prd` |
| `preferences` | `meta-developer-profile` |
| `presigned-url` | `stack-minio` |
| `print` | `doc-html-render` |
| `prioritization` | `product-roadmap` |
| `product-spec` | `product-prd` |
| `profile` | `meta-developer-profile` |
| `progress` | `doc-project-status`, `tool-rakit-status`, `tool-rakit-sync-progress` |
| `project-health` | `doc-project-status` |
| `project-structure` | `stack-django` |
| `prototype` | `design-wireframe-spec` |
| `pytest` | `stack-pytest-django` |
| `python` | `stack-django` |
| `qa` | `qa-uat-release` |
| `quality-gate` | `qa-quality-gate`, `tool-rakit`, `tool-rakit-verify` |
| `query-optimization` | `stack-postgresql` |
| `queue` | `stack-celery` |
| `rakit` | `tool-rakit`, `tool-rakit-ask-human`, `tool-rakit-claim-ticket`, `tool-rakit-new-task`, `tool-rakit-release`, `tool-rakit-status`, `tool-rakit-sync-progress`, `tool-rakit-uat`, `tool-rakit-verify` |
| `recall` | `meta-agent-memory` |
| `refactoring` | `dev-code-patterns`, `dev-refactor-large-files` |
| `release` | `tool-rakit-release` |
| `release-notes` | `ops-release` |
| `release-readiness` | `qa-quality-gate` |
| `render` | `doc-html-render` |
| `requirements` | `product-prd` |
| `response-envelope` | `stack-drf` |
| `rest-api` | `stack-drf` |
| `retire` | `meta-skill-library` |
| `retroactive-docs` | `doc-module` |
| `retry` | `stack-celery` |
| `riverpod` | `stack-flutter` |
| `roadmap` | `product-roadmap` |
| `s3` | `stack-minio` |
| `scope` | `meta-agent-memory`, `product-prd` |
| `screen-states` | `design-wireframe-spec` |
| `secrets` | `sec-baseline` |
| `security` | `sec-baseline` |
| `semantic-html` | `stack-picocss` |
| `semver` | `ops-release`, `tool-rakit-release` |
| `serializer` | `stack-drf` |
| `server-rendered` | `stack-alpinejs` |
| `service-layer` | `stack-django` |
| `session-summary` | `doc-project-status` |
| `skills` | `meta-skill-library` |
| `skills-home` | `meta-skill-library` |
| `ssl` | `ops-deploy-vps` |
| `status` | `doc-project-status`, `tool-rakit-status` |
| `subprocess` | `dev-ai-cli-integration` |
| `success-metrics` | `product-prd` |
| `svg` | `doc-html-render` |
| `swagger` | `doc-api` |
| `sync` | `meta-skill-library`, `tool-rakit-sync-progress` |
| `systemd` | `ops-deploy-vps` |
| `tag` | `ops-release` |
| `tdd` | `tool-rakit-claim-ticket` |
| `templates` | `stack-django-cotton` |
| `test` | `tool-rakit-verify` |
| `test-plan` | `qa-uat-release` |
| `testing` | `stack-flutter`, `stack-pytest-django` |
| `theme` | `doc-html-render` |
| `ticket` | `tool-rakit`, `tool-rakit-claim-ticket`, `tool-rakit-new-task`, `tool-rakit-status` |
| `toc` | `doc-html-render` |
| `token-auth` | `stack-drf` |
| `tokens` | `meta-ai-token-strategy` |
| `traceability` | `product-user-story` |
| `trade-off` | `arch-adr` |
| `uat` | `qa-uat-release`, `tool-rakit-uat` |
| `ui-spec` | `design-wireframe-spec` |
| `up-to-date-docs` | `tool-context7` |
| `user-story` | `product-user-story` |
| `ux` | `design-wireframe-spec` |
| `versioning` | `ops-release` |
| `vps` | `ops-deploy-vps` |
| `walkthrough` | `doc-module` |
| `wireframe` | `design-wireframe-spec`, `tool-figcraft` |
| `workflow` | `dev-ai-assisted-workflow`, `tool-rakit` |
| `xss` | `sec-baseline` |

## 20. Siklus Hidup Skill

| Aksi | Perintah |
|---|---|
| Cari skill (lokal + ekosistem) | `skill find <kata>` |
| Buat baru | `skill new <nama>` atau `skill new <nama> --ai "deskripsi"` |
| Ubah | `skill edit <nama>` atau `skill ai <nama> "instruksi"` (validasi otomatis) |
| Pensiunkan / arsipkan | `skill retire <nama> --replaced-by <baru> [--archive]` |
| Pulihkan dari arsip | `skill restore <nama>` |
| Impor skill pihak ketiga | `skill vendor add <path-atau-url-git>` |
| Cek sebelum instal | `skill check preflight` |
| Pasang / sinkron ke AI agent | `skill sync` |
