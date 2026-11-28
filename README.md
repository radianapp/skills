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
scripts/                       # katalog, cek, instal, vendor
docs/                          # INSTALL, PACKAGES, SKILL-AUDIT, NAKHODA (+ HTML)
index.md / index.html          # katalog (generated)
catalog.json                   # katalog untuk mesin (generated)
local/                         # file pribadi, tidak di-commit
```

## CLI `skill`

Semua pengelolaan lewat satu perintah: `.\skill.ps1` (PowerShell), `skill.cmd` (cmd),
atau `./skill.sh` (Linux/macOS/Git Bash). Tanpa argumen akan tampil **menu interaktif**.

```bash
skill doctor                         # cek Python, paket, git, AI CLI
skill list | search <kata> | info <nama>
skill new <nama> [--ai "deskripsi"]  # skill baru dari template, atau ditulis AI
skill edit <nama>                    # buka editor → validasi otomatis
skill ai <nama> "instruksi"          # AI (claude/codex/gemini) mengedit skill → validasi otomatis
skill build                          # validasi + catalog.json + index.html
skill check [content|install|all|preflight] [--report]
skill sync                           # build → cek → preflight → install --prune (dengan konfirmasi)
skill install [--target ...]         # pasang ke AI agent sesuai skill.config.yaml
skill retire <nama> --replaced-by <baru> | --no-replacement [--archive]
skill restore <nama>
skill vendor add <path|url-git>      # impor skill pihak ketiga (dipindai dulu)
skill find <kata>                    # cari di katalog lokal + ekosistem skills.sh
skill eval <nama>                    # jalankan test case (claude plugin eval)
skill hooks install                  # git hook: validasi sebelum commit, sync setelah pull
skill home --apply                   # set SKILLS_HOME agar AI di project lain menemukan CLI ini
skill init <folder> [--name X]       # buat repo skill overlay baru (mis. runs-skills)
skill upstream sync                  # (repo overlay) ambil/perbarui repo inti
skill tooling update                 # (repo overlay) salin script/CLI terbaru dari repo inti
```

Perintah yang mengubah file atau folder AI agent selalu menampilkan rencana (dry-run) dan
meminta konfirmasi; tambahkan `--dry-run` untuk hanya melihat rencana, `--yes` untuk
otomatisasi. Pengaturan default ada di `skill.config.yaml`. Aturan untuk AI yang mengedit
repo ini ada di `AGENTS.md` (dibaca otomatis oleh Claude Code, Codex, Gemini, dll.).

### Dipakai dari project lain

Jalankan `skill home --apply` sekali. Skill `meta-skill-library` (ikut terpasang) mengajari
AI di project mana pun untuk mengubah skill di repo ini lewat `$SKILLS_HOME`, bukan
mengedit salinan di `~/.agents/skills` atau `~/.claude/skills` yang akan tertimpa saat sync.

### Repo skill lain (overlay)

Skill khas organisasi atau project (mis. `runs-skills`) dibuat di repo terpisah yang
memakai repo ini sebagai *upstream*: `skill init ../runs-skills`. Repo overlay hanya
berisi skill `org-*` miliknya; `skill install` di sana ikut memasang skill inti. Penanda
instalasi menyimpan nama repo sehingga `--prune` satu repo tidak menghapus skill repo lain.
Detail: CONVENTIONS.md §9a.

Dokumen: [CONVENTIONS](CONVENTIONS.html) · [Instalasi](docs/INSTALL.html) ·
[Paket kerja](docs/PACKAGES.html) · [Audit skill lama](docs/SKILL-AUDIT.html) ·
[Integrasi Nakhoda](docs/NAKHODA.html) · [CHANGELOG](CHANGELOG.md)
