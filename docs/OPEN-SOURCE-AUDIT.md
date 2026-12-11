# Audit Kesiapan Open Source (`radian-skills`)

Dokumen ini merangkum pemilahan berkas dan folder di repositori sebelum dipublikasikan sebagai proyek open-source berlisensi **MIT** (`LICENSE`).

## 1. Boleh Dibagikan (Publik / Open Source)

Seluruh komponen inti berikut aman untuk dipublikasikan karena generik dan bebas kredensial:

| Path | Keterangan |
|---|---|
| `LICENSE`, `README.md`, `CONVENTIONS.md`, `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` | Lisensi MIT, dokumentasi utama, dan aturan standar skill |
| `taxonomy.yaml`, `VERSION`, `CHANGELOG.md` | Kosakata terkontrol (domain, phase, type, role) dan catatan versi |
| `skill.ps1`, `skill.sh`, `skill.cmd` | Wrapper CLI lintas OS (Windows / Linux / macOS) |
| `scripts/` *(kecuali `__pycache__/`)* | CLI (`skill_cli.py`), katalog, validator keamanan, installer, dan Web Skill Manager (`skill_ui.py`) |
| `skills/` | Koleksi Agent Skills generik beserta `references/`, `evals/`, dan `assets/` |
| `summaries/`, `packages/`, `roles/`, `schemas/` | Ringkasan non-teknis, bundel paket, definisi peran, dan skema JSON |
| `docs/USER-GUIDE.html`, `docs/DOMAINS.md`, `docs/WORKFLOW.md`, `docs/INSTALL.md`, `docs/img/` | Dokumentasi penggunaan dan panduan teknis |
| `landing.html`, `index.html`, `index.md`, `catalog.json` | Landing page open-source dan katalog skill hasil generate |

> **Catatan hasil pemindaian path/nama lokal:** Tidak ditemukan API key, token, atau rahasia di dalam `skills/` maupun `scripts/`. Beberapa berkas HTML hasil render lama di `docs/*.html` dan `README.html` hanya memuat nama contoh generik atau perlu di-render ulang agar konsisten.

---

## 2. Tidak Boleh Dibagikan / Wajib Dikecualikan (Privat / Lokal / Besar)

Berkas dan folder berikut **jangan** ikut di-push ke repositori publik:

| Path | Status Saat Ini | Alasan & Rekomendasi |
|---|---|---|
| `local/` | Sudah di `.gitignore` | Berisi `developer-profile.md`, `eval-bundle.tgz`, `eval-results.tgz`, dan `backlog-eval.json` milik mesin lokal |
| `backups/` | Sudah di `.gitignore` | Cadangan lokal |
| `.upstream/` | Sudah di `.gitignore` | Clone repo upstream |
| `results/`, `*.mp4`, `*.webm` | Sudah di `.gitignore` | Hasil uji sementara dan video bukti |
| `.rakit/`, `rakit.yaml`, `TASKS.md` | Sebagian belum di `.gitignore` | Konfigurasi & metadata orkestrasi proyek internal RAKIT (`.rakit/workspace.json`) |
| `Claude outputs/` | Belum di `.gitignore` | Folder keluaran kerja lokal |
| `skills.zip` (~14.5 MB) | Belum di `.gitignore` | Berkas arsip biner besar; distribusikan lewat GitHub Releases bila perlu |
| `scripts/__pycache__/`, `*.pyc` | Belum di `.gitignore` | Bytecode Python hasil eksekusi lokal |
| `.agents/`, `.claude/` | Belum di `.gitignore` | Folder instalasi skill agen lokal di workspace |
| `skill.config.yaml` | Ter-track | Berisi preferensi mesin lokal (`ai_agent: agy`, `targets`); pertimbangkan mengganti menjadi `skill.config.example.yaml` jika ingin tiap kontributor punya config sendiri |

---

## 3. Rekomendasi Tambahan `.gitignore` Sebelum Publish

Tambahkan baris berikut ke `.gitignore` sebelum `git push` ke repositori publik:

```gitignore
__pycache__/
*.py[cod]
Claude outputs/
skills.zip
.rakit/
.agents/
.claude/
```
