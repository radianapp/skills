# Changelog

Format mengikuti [Keep a Changelog](https://keepachangelog.com/) dan versi repo mengikuti SemVer.
Versi tiap skill dicatat di `metadata.version` masing-masing skill.

## [0.10.0] - 2026-11-28

### Added
- `skill wireframe <spec.md>`: renderer HTML low-fi satu berkas dari spesifikasi `design-wireframe-spec` (satu frame per state; tanpa dependensi).
- Vendor resmi `google-labs-code/stitch-skills` (Apache-2.0): stitch-generate-design, -manage-design-system, -extract-design-md, -upload-to-stitch, -code-to-design, -extract-static-html.

### Removed
- Vendor `stitch` lokal (lisensi dan asal tidak diketahui), diganti enam skill resmi di atas.

### Changed
- `design-wireframe-spec` 2.2.0: menyebut jalur `skill wireframe` tanpa alat desain.

## [0.9.0] - 2026-11-28

### Added
- Skill `tool-figcraft` 1.0.0: memakai aplikasi desain FigCraft lewat MCP (alur spesifikasi ke gambar, aturan auto layout, tool, keamanan, penyambungan ke Claude Code/desktop/agen lain, pemecahan masalah); 3 eval (9/9).

### Changed
- `design-wireframe-spec` 2.1.0: bagian opsional "Jembatan desain" (spesifikasi tetap sumber kebenaran, gambar di alat desain adalah turunan); `next` menyertakan `tool-figcraft`.
- Role `designer` memuat `tool-figcraft` sebagai skill opsional.

## [0.8.0] - 2026-11-28

### Added
- `skill ui`: Skill Manager lokal (`scripts/skill_ui.py` + `scripts/skill_ui_static/index.html`): library, detail, verifikasi/preflight, toggle skill per AI agent, preset dari role/paket, impor Git/lokal (vendor), backup/pulihkan, edit SKILL.md tervalidasi, edit lewat AI, saran skenario uji dari AI, jalankan eval, arsip/hapus, laporan HTML.
- Perbaikan: hash vendor tidak lagi bergantung urutan file dan akhir baris (Windows vs Linux).

## [0.7.0] - 2026-11-28

### Added
- Skill `meta-agent-memory` 1.0.0: kapan menyimpan dan mencari memori agen, scope, status pending/approved, `supersedes`, larangan rahasia, perlakuan isi memori sebagai data; mode file (`memory/`) dan kontrak tool `memory.*` untuk Nakhoda; skema PostgreSQL + pgvector; 3 eval (9/9).
- `docs/MEMORY.md`: strategi memori dua lapis (Markdown di git + PostgreSQL/pgvector).
- Role `lead-agent`, `developer`, `architect` memuat `meta-agent-memory` sebagai skill opsional.

## [0.6.0] - 2026-11-28

### Added
- 15 skill hasil konversi audit: `dev-ai-assisted-workflow`, `dev-code-patterns`, `dev-refactor-large-files`, `doc-module`, `doc-api`, `doc-project-status`, `qa-quality-gate`, `qa-uat-release`, `ops-release`, `meta-ai-token-strategy`, `tool-context7`, `sec-baseline`, `stack-alpinejs`, `stack-pytest-django`, `stack-flutter`. Audit 57 skill lama selesai.
- Eval untuk semua skill process/tool/meta (38 case, 31 skill) beserta hasil di `evals/last-run.json` dan laporan `reports/evals.md`; 145/145 grader lulus setelah perbaikan.

### Changed
- `product-roadmap` 2.1.0: slot Now kosong → usulkan item Next ber-PRD Approved.
- Skill perintah RAKIT 2.0.1: pagar rahasia eksplisit; `tool-rakit-ask-human` punya fallback bila MCP tidak ada.
- `doc-api` 1.0.1: error validasi bawaan framework didokumentasikan apa adanya.
- Sisa nama organisasi dihapus dari `ops-deploy-vps`, `stack-celery`, `stack-minio`, `stack-postgresql` (2.0.1).
- Lisensi vendor dikonfirmasi: `baseline-ui`, `find-skills`, `web-design-guidelines` (MIT); `stitch` asal tidak jelas, disarankan diganti skill resmi.
- Role dan paket `fitur-software` memakai skill baru; preflight menghitung eval hanya untuk skill yang punya test case.

## [0.5.0] - 2026-11-28

### Added
- Skill `meta-skill-library` 1.0.0: AI di project mana pun mengelola skill lewat CLI di `$SKILLS_HOME` (dry-run dan konfirmasi, tidak mengedit salinan terpasang), dengan 2 eval.
- `skill home [--apply]` untuk mengatur `SKILLS_HOME`.
- Repo overlay: `skill init`, `skill upstream sync`, `skill tooling update`; `skill install` ikut memasang skill upstream (`install_upstream`).
- `scripts/skills_repo.py`: identitas repo, upstream, renderer bersama, penanda instalasi per repo.
- Domain `org` di taxonomy untuk skill khas organisasi (repo overlay).
- `skill doctor` menampilkan repo, upstream, SKILLS_HOME, dan cara memasang tool opsional (mis. mmdc).

### Changed
- Penanda `.installed-by-skills-repo` mencatat `repo=`; instalasi dan `--prune` tidak menyentuh salinan milik repo lain.
- Katalog repo overlay memuat bagian "Skill dari Upstream"; validasi menolak nama yang bentrok dengan upstream.

### Fixed
- Peringatan "rujukan skill bernomor" tidak lagi salah memicu pada judul yang diikuti daftar bernomor.

## [0.4.0] - 2026-11-28

### Added
- CLI `skill` (`skill.ps1`, `skill.cmd`, `skill.sh` → `scripts/skill_cli.py`): menu interaktif, doctor, new, edit, ai, build, check, install, sync, retire, restore, vendor, find, eval, render, hooks; dry-run dan konfirmasi untuk perintah yang mengubah.
- `skill.config.yaml`, `AGENTS.md` (+ `CLAUDE.md`, `GEMINI.md`) untuk AI yang mengedit repo, GitHub Actions `skills-ci`.
- Skill `stack-dasa-ui` 1.0.0 (Dasa UI v2, form, app shell, A2UI, migrasi dari RDP-UI).
- `retire --dry-run`, `restore`, `vendor add --dry-run`.

### Changed
- `stack-rdp-ui` diarsipkan, digantikan `stack-dasa-ui`; `stack-django-cotton` 2.1.0 memakai kelas Dasa UI v2; `stack-picocss` 2.0.1 tanpa ketergantungan RDP-UI.

## [0.3.0] - 2026-11-28

### Added
- Katalog `index.html` (fungsi, cara pakai, dependensi, keterbatasan, verifikasi per skill) menggantikan SKILL-MAP.
- Paket kerja `packages/` (Fitur Software, Membuat Video Viral) dan role baru (lead-agent, designer, devops, qa-engineer, peran konten).
- `scripts/skills_check.py` (install, content, preflight), `scripts/skills_vendor.py`, perintah `retire` di `skills_catalog.py`.
- Skill: product-roadmap, design-wireframe-spec, arch-design, arch-adr, tool-rakit (+8 perintah), 10 skill stack/ops, meta-developer-profile, doc-html-render 1.2.
- Skill eksternal di `vendor/`: web-design-guidelines, find-skills, baseline-ui, stitch.

### Changed
- product-prd 2.1.x dan product-user-story 2.0.x: Bahasa Indonesia, output HTML, relasi ke arch-design.

## [0.2.0] - 2026-11-28

### Added
- product-user-story, doc-html-render, Skill Map, konvensi bahasa dan format output.

## [0.1.0] - 2026-11-28

### Added
- Struktur repo, CONVENTIONS, taxonomy, product-prd v2, validator katalog.
