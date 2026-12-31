# Skills

Satu sumber kebenaran untuk semua Agent Skills: dipakai manusia, AI agent (Claude, Codex,
Gemini, Antigravity, OpenCode, Copilot, Cursor), dan orkestrator Lead Agent (mis. Nakhoda).

Mulai dari **[index.html](index.html)**: katalog semua skill, fungsi, cara pakai,
dependensi, keterbatasan, paket kerja, dan status verifikasi.

```
skills/<domain>-<subjek>/      # skill buatan sendiri (SKILL.md, references/, assets/, scripts/, evals/)
vendor/<nama>/                 # skill pihak ketiga, apa adanya + VENDOR.yaml
archive/<nama>/                # skill yang sudah dipensiunkan
roles/<role>.yaml              # profil agen: skill + tools + serah terima
packages/<id>.yaml             # paket kerja: tahapan, agen, gate
schemas/                       # JSON Schema untuk role, paket, catalog.json
taxonomy.yaml                  # kosakata baku (domain, type, phase, role)
summaries/                     # ringkasan bahasa sederhana per skill (dibuat AI)
scripts/                       # katalog, cek, instal, vendor, skill_ui (Skill Manager web)
docs/                          # WORKFLOW, INSTALL, PACKAGES, SKILL-AUDIT, NAKHODA (+ HTML)
index.md / index.html          # katalog (generated)
catalog.json                   # katalog untuk mesin (generated)
local/                         # file pribadi, tidak di-commit
```

## CLI `skills`

Semua pengelolaan lewat satu perintah global **`skills`**: `.\skills.ps1` (PowerShell),
`skills.cmd` (cmd), atau `./skills.sh` (Linux/macOS/Git Bash — memakai bentuk jamak
`skills` agar tidak bentrok dengan `/usr/bin/skill` bawaan Linux). Wrapper lama
(`skill.ps1`/`skill.cmd`/`skill.sh`) tetap dipertahankan untuk kompatibilitas. Tanpa
argumen akan tampil **menu interaktif**.

```bash
skill doctor                         # cek Python, paket, git, AI CLI
skill list | search <kata> | info <nama>
skill new <nama> [--ai "deskripsi"]  # skill baru dari template, atau ditulis AI
skill edit <nama>                    # buka editor → validasi otomatis
skill ai <nama> "instruksi"          # AI (claude/codex/gemini) mengedit skill → validasi otomatis
skill build                          # validasi + catalog.json + index.html
skill check [content|install|all|preflight] [--report]
skill sync                           # build → cek → preflight → install --prune (dengan konfirmasi)
skill tidy [--dry-run]               # rapikan folder agent: skill lama/kedaluwarsa/duplikat diarsipkan (tanya per skill)
skill install [--target ...]         # pasang ke AI agent sesuai skill.config.yaml
skill retire <nama> --replaced-by <baru> | --no-replacement [--archive]
skill restore <nama>
skill vendor add <path|url-git>      # impor skill pihak ketiga (dipindai dulu)
skill find <kata>                    # cari di katalog lokal + ekosistem skills.sh
skill eval <nama>                    # jalankan test case (claude plugin eval)
skill wireframe docs/wireframe/x.md    # spesifikasi wireframe → HTML low-fi
skill ui                             # Skill Manager lokal di browser (lihat bagian di bawah)
skill summarize --all                  # ringkasan bahasa sederhana (non-teknis) tiap skill -> summaries/
skill hooks install                  # git hook: validasi sebelum commit, sync setelah pull
skill home --apply                   # set SKILLS_HOME agar AI di project lain menemukan CLI ini
skill init <folder> [--name X]       # buat repo skill overlay baru (mis. runs-skills)
skill upstream sync                  # (repo overlay) ambil/perbarui repo inti
skill tooling update                 # (repo overlay) salin script/CLI terbaru dari repo inti
```

Perintah yang mengubah file atau folder AI agent selalu menampilkan rencana (dry-run) dan
meminta konfirmasi; tambahkan `--dry-run` untuk hanya melihat rencana, `--yes` untuk
otomatisasi. Pengaturan default ada di `skill.config.yaml`, termasuk `ai_model` (patok model AI agar hasil konsisten antar mesin). Aturan untuk AI yang mengedit
repo ini ada di `AGENTS.md` (dibaca otomatis oleh Claude Code, Codex, Gemini, dll.).

### Dipakai dari project lain

Jalankan `skill home --apply` sekali. Skill `meta-skill-library` (ikut terpasang) mengajari
AI di project mana pun untuk mengubah skill di repo ini lewat `$SKILLS_HOME`, bukan
mengedit salinan di `~/.agents/skills` atau `~/.claude/skills` yang akan tertimpa saat sync.

### Instalasi global (Windows & Linux/macOS)

Untuk **Linux/macOS**, `install-global.sh` menetapkan `SKILLS_HOME`, membuat symlink
`~/.local/bin/skills` (tidak menyentuh `/usr/bin/skill`), dan memasang skill ke seluruh
target global:

```bash
chmod +x ./install-global.sh ./skills.sh
./install-global.sh           # tambahkan --dry-run untuk melihat rencana
```

Untuk **Windows**, `install-global.ps1` menetapkan `SKILLS_HOME`, menambahkan repo ke
`PATH` user (sehingga perintah `skills` langsung tersedia), dan memasang skill ke seluruh
target global yang didukung:

```powershell
.\install-global.ps1
```

Lihat rencana tanpa mengubah folder skill:

```powershell
.\install-global.ps1 -DryRun
```

Target atau opsi dapat dibatasi, misalnya:

```powershell
.\install-global.ps1 -Targets agents,copilot,claude
.\install-global.ps1 -IncludeVendor:$false -Prune:$false
```

Claude Desktop/claude.ai tidak memakai folder global yang sama; unggah ZIP skill melalui
pengaturan Skills aplikasi tersebut. Buka terminal baru setelah instalasi agar perubahan
`PATH` dan `SKILLS_HOME` tersedia di proses lain.

### Repo skill lain (overlay)

Skill khas organisasi atau project (mis. `runs-skills`) dibuat di repo terpisah yang
memakai repo ini sebagai *upstream*: `skill init ../runs-skills`. Repo overlay hanya
berisi skill `org-*` miliknya; `skill install` di sana ikut memasang skill inti. Penanda
instalasi menyimpan nama repo sehingga `--prune` satu repo tidak menghapus skill repo lain.
Detail: CONVENTIONS.md §9a.

Dokumen: [**Workflow (mulai di sini)**](docs/WORKFLOW.md) · [CONVENTIONS](CONVENTIONS.html) · [Instalasi](docs/INSTALL.html) ·
[Paket kerja](docs/PACKAGES.html) · [Audit skill lama](docs/SKILL-AUDIT.html) ·
[Integrasi Nakhoda](docs/NAKHODA.html) · [CHANGELOG](CHANGELOG.md)

## Skill Manager (web lokal)

```bash
skill ui                  # http://127.0.0.1:8765, tanpa instalasi tambahan
skill ui --port 9000 --no-browser
```

| Halaman | Fungsi |
|---|---|
| Panduan | Workflow dari persiapan, buat/edit skill, validasi, eval, sync, rapikan folder agent, sampai rilis (dibaca langsung dari `docs/WORKFLOW.md`) |
| Dashboard | Ringkasan, status folder tiap AI agent, bangun katalog, sync (dry-run lalu konfirmasi) |
| Library | Cari/filter skill, detail, toggle aktif per AI agent, **buat skill baru** (template atau ditulis AI, dengan dry-run) |
| Detail skill | Ringkasan, edit SKILL.md (divalidasi, otomatis dikembalikan bila gagal), edit lewat AI, test case + saran skenario dari AI, temuan keamanan, arsip/hapus, laporan |
| AI Agent | Matriks skill x AI agent |
| Presets | Terapkan role atau paket ke AI agent (tambah atau hanya preset) |
| Paket & Role | Tahapan paket, kesiapan skill (tersedia vs rencana), gate, peringatan; buat/edit YAML paket dan role dengan validasi skema + pratinjau diff |
| Install & Backup | Impor skill dari Git/lokal (vendor: sha256, lisensi, pemindaian), backup dan pulihkan |
| Verifikasi | Preflight GO/NO-GO, standar, keamanan, integritas vendor |
| Arsip, Laporan | Pulihkan skill terarsip; laporan HTML per skill dan seluruh repo |

Keamanan: hanya `127.0.0.1`, token sesi pada setiap aksi, validasi Host, dry-run dan konfirmasi untuk
aksi berat, hapus butuh mengetik nama (dipindah ke `.trash/`, bukan hapus permanen). Hanya skill yang
dipasang repo ini yang bisa dinonaktifkan dari UI.
