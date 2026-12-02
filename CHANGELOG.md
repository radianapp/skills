# Changelog

Format mengikuti [Keep a Changelog](https://keepachangelog.com/) dan versi repo mengikuti SemVer.
Versi tiap skill dicatat di `metadata.version` masing-masing skill.

## [0.15.0] - 2026-12-02

### Added
- `skill eval` menulis laporan `evals/last-run.md`: apa yang dijalankan, ringkasan per case (LULUS / GAGAL / TIDAK TERUJI, turn, durasi, biaya), tabel grader dengan suara juri dan kriteria, diagnosis error lingkungan (bash WSL, scaffold, sandbox, login), dan langkah berikutnya. Ditulis juga bila semua run error.
- Favicon Skill Manager (`scripts/skill_ui_static/favicon.svg`, route `/favicon.svg`) dan favicon data-URI di `index.html` hasil `skill build`.

### Changed
- Status eval `belum lengkap` (bukan `lulus`) bila semua case yang berjalan lulus tetapi ada case yang tidak teruji.
- `product-prd` 2.2.0: setiap angka usulan (target, ambang guardrail, metric leading, NFR) wajib bertanda `[ASUMSI]` dan dirujuk Open Question; checklist In Scope ke FR; baris Won't boleh tanpa goal. Contoh di `references/section-guide.md`.
- `design-wireframe-spec` 2.3.1: template 12 section (states dengan teks pesan, responsive, accessibility, revision history), tabel best practice dan risiko, eval `05-navigation-validation`.
- `stack-postgresql` 2.1.0: hub ringkas + 8 references (index, ORM, pooling, anti-pattern, schema & partisi, backup & PITR, maintenance, pgvector); klaim diverifikasi di PostgreSQL 16 dan Django 5.2; 3 eval.

### Fixed
- Judul versi 0.13.2 sampai 0.14.1 diberi format `[x.y.z]` agar terbaca preflight (`Versi & CHANGELOG`).

## [0.14.1]

- `skill eval` default jadi mode cepat (1 run per case, tanpa pembanding tanpa-skill; sekitar 1/6 waktu dan biaya). `--full` untuk 3 run + pembanding. Config: `eval_runs`, `eval_ablation`. UI: tombol "Eval cepat" dan "Eval lengkap".
- Case yang semua run-nya error karena lingkungan (mis. scaffold) ditandai "tidak teruji" dan tidak dihitung gagal.
- Peringatan bila `bash` di Windows bukan Git Bash. `place-files.sh` product-prd mencetak diagnostik bila folder files/ tidak ketemu.

## [0.14.0]

- Ringkasan bahasa sederhana untuk tiap skill: `summaries/<nama>.md`, dibuat AI (hanya baca) dari SKILL.md dan references/.
  Sembilan bagian tetap: singkatnya, untuk apa, dipakai di mana, siapa pemakainya, contoh kasus, mengapa perlu,
  bekerja bersama skill lain, bahan masuk dan hasil, tips dan batasan. Berlaku juga untuk skill vendor.
- `skill summarize <nama>|--all [--force] [--dry-run]`; ringkasan ditandai usang bila SKILL.md atau references/ berubah.
- Skill Manager: tab Ringkasan menampilkan penjelasan sederhana (dengan tombol buat/perbarui), Dashboard punya tombol massal.
- `skill edit/ai/new` mengingatkan bila ringkasan belum ada atau usang. Aturan baru di AGENTS.md.
- Grader `05-fr-traceable` (product-prd) tidak lagi menuntut G-xx pada baris Won't; skrip `place-files.sh` kompatibel path Windows.

## [0.13.2]

- `skill eval`: Bash tidak lagi diberikan di Windows (sandbox belum aktif membuat claude menolak semua run). Override lewat `eval_allow_tools`.
- `skill eval` membaca `last-run-result.json`: `passed/total` case nyata, pass rate, delta ablation, grader yang gagal per case. Status: `lulus` atau `di bawah ambang`.
- Bila semua run error karena lingkungan (sandbox, scaffold, login), `last-run.json` tidak diubah.

## [0.13.1] - 2026-11-29

### Fixed
- `skill eval` gagal dengan "is not a trusted plugin directory" saat dijalankan dari Skill Manager (job latar belakang tidak punya terminal untuk konfirmasi). Kini memasang `--trust-plugin` setelah rencana (dry-run) disetujui di UI atau `--yes`; rencana menyebutkannya.
- `skill eval` tidak lagi menimpa `evals/last-run.json` bila eval tidak selesai; hasil lama disimpan utuh di `previous` bila eval selesai. Sebelumnya run yang gagal menghapus hasil terakhir (mis. 13/13).
- Skill Manager tidak lagi menampilkan "/3 kriteria lulus" saat angka belum terbaca; menampilkan status dan model.

### Changed
- `skill eval` memakai `--no-publish` secara default (laporan memuat prompt dan keluaran); `eval_publish: true` di config untuk mengizinkan publikasi.
- `skill eval` berhenti dengan pesan jelas di Windows bila test case butuh `place-files.sh` tetapi bash tidak ada.
- `dev-ai-cli-integration` 1.0.1: catatan agar hasil lama tidak ditimpa oleh run yang gagal; baris pemecahan masalah untuk galat kepercayaan folder.

## [0.13.0] - 2026-11-29

### Added
- `ai_model` dan `ai_judge_model` di `skill.config.yaml`: model AI dipatok untuk `skill ai`, `skill new --ai`, saran skenario di Skill Manager, dan `skill eval` (`--model`, `--judge-model`). Kosong = default CLI. `skill doctor` dan footer Skill Manager menampilkan model aktif; `ai_command` mendukung placeholder `{model}`.
- Skill `dev-ai-cli-integration` 1.0.0 (draft): menyambungkan aplikasi ke AI CLI secara non-interaktif (CLI vs SDK, hak minimum, model dipatok, job dengan timeout, parse JSON, validasi hasil edit); `scripts/ai_cli.py` dengan 11 uji mandiri; 3 eval (15/15 dengan skill, 8/15 tanpa skill; satu run per kasus, penilai = penulis skill).
- Role `developer` memuat `dev-ai-cli-integration` sebagai skill opsional.

### Changed
- `skill eval` tidak lagi menimpa `evals/last-run.json` dengan angka kosong tanpa jejak: mencatat model, juri, status lulus/gagal dari exit code, dan menyimpan hasil lama di `previous`. Skema keluaran `claude plugin eval --json` belum diverifikasi, jadi `passed` tetap null sampai terbaca pasti.
- Saran skenario di Skill Manager memakai perintah hak minimum yang sama dengan CLI (`ai_command_for(..., readonly=True)`).

## [0.12.0] - 2026-11-29

### Added
- Skill Manager halaman **Paket & Role**: tahapan tiap paket (agen, skill, output, gate), kesiapan skill tersedia vs rencana, peringatan (paket `active` dengan skill belum ada, paket tanpa gate), role beserta tools, serah terima, dan paket yang memakainya.
- Buat dan edit `packages/*.yaml` dan `roles/*.yaml` dari UI: YAML diparse, divalidasi skema dan aturan repo, pratinjau diff, lalu katalog dibangun ulang. Endpoint `/api/defs`, `/api/def`, `/api/def/template`, `/api/def/save`.
- Tombol **Skill baru** di Library kini benar-benar membuat skill (`skill new --yes`, opsional `--ai`) sebagai job dengan pratinjau dry-run, lalu membuka detail skill. Sebelumnya hanya menampilkan perintah untuk disalin. Endpoint `/api/skill/new`.

## [0.11.0] - 2026-11-28

### Added
- `tool-figcraft` 1.1.0: mode on-brand (gambar mengikuti design system proyek) dengan `references/gaya-design-system.md` (urutan kerja, token Dasa UI v2 yang terdokumentasi, aturan struktur form dan app shell); eval `on-brand-dasa-ui` (4/4).

## [0.10.1] - 2026-11-28

### Fixed
- `skill find` dan perintah yang memanggil `npx`/`claude` gagal dengan FileNotFoundError di Windows (berkas .cmd tidak ditemukan CreateProcess); kini memakai path lengkap dan memberi pesan jelas bila perintah tidak ada. Berlaku juga di Skill Manager.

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
