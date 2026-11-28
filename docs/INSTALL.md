# Panduan Instalasi Skill ke AI Agent

| Field | Value |
|---|---|
| Version | 1.4 |
| Date | 2026-11-28 |
| Berlaku untuk | Claude (Code, Desktop, claude.ai), OpenAI Codex, Gemini CLI, Google Antigravity, OpenCode, GitHub Copilot, Cursor |

## 1. Ringkasan

Semua skill di repo ini memakai format **Agent Skills** (folder berisi `SKILL.md`),
standar terbuka yang dibaca oleh banyak AI agent. Artinya satu skill cukup ditulis
sekali, lalu **dipasang** ke folder yang dibaca masing-masing agent. Repo ini tetap
menjadi satu-satunya tempat mengedit; folder agent hanyalah salinan atau tautan.

Cara tercepat (memasang semua skill aktif untuk hampir semua agent):

```powershell
git clone <url-repo-skills> skills; cd skills
pip install markdown pyyaml jsonschema
.\skill.ps1 doctor     # cek lingkungan
.\skill.ps1 sync       # build → cek → preflight → pasang ke AI agent (dengan konfirmasi)
```

Agar AI di project lain tahu letak repo ini (dipakai skill `meta-skill-library`):

```powershell
.\skill.ps1 home --apply   # Windows: setx SKILLS_HOME; Linux/macOS: export di ~/.bashrc atau ~/.zshrc
```

Di Linux/macOS pakai `./skill.sh`; di cmd pakai `skill.cmd`. Target, scope, dan opsi
instalasi diatur di `skill.config.yaml`. Perintah `python scripts/install_skills.py ...`
di bawah tetap bisa dipakai langsung bila perlu kontrol penuh.

Dua lokasi itu sudah mencakup Claude Code, Codex, Gemini CLI, OpenCode, GitHub
Copilot, Cursor, dan Antigravity (workspace). Antigravity global dan claude.ai butuh
langkah tambahan (bagian 4).

### Sebelum instalasi

Jalankan pemeriksaan go/no-go, lalu selesaikan catatan WARN yang relevan:

```bash
skill check preflight --report
```

| Pemeriksaan | Kenapa penting |
|---|---|
| Validasi standar & paket | Skill dan paket mengikuti CONVENTIONS dan skema |
| Keamanan & format isi | Tidak ada perintah berbahaya, kredensial, atau prompt injection |
| Integritas & lisensi vendor | Skill pihak ketiga tidak diubah diam-diam dan boleh dipakai |
| Test case perilaku (evals) | Skill benar-benar berperilaku sesuai harapan, bukan hanya rapi formatnya |
| Versi, CHANGELOG, git tag | Tahu persis versi mana yang terpasang di setiap mesin |
| Skill lama di folder agent | Mencegah agent memilih versi lama dengan fungsi yang sama |

Urutan yang disarankan untuk pertama kali: jalankan evals untuk skill prioritas, arsipkan
skill lama dari folder agent, commit + tag versi, pasang ke **satu** agent dulu
(mis. Claude Code) untuk uji coba, baru ke semua agent.

## 2. Alur

![Alur instalasi skill dari repo ke tiap AI agent](img/install-alur.svg)

| Langkah | Yang terjadi |
|---|---|
| 1. Edit di repo | Skill diubah, divalidasi (`skills_catalog.py build`), di-commit |
| 2. Install | `install_skills.py` menyalin (atau symlink) skill ke folder agent; folder `evals/` tidak ikut |
| 3. Reload | Agent dimulai ulang atau perintah reload skill dijalankan |
| 4. Uji | Minta agent menyebut skill yang tersedia, lalu coba satu prompt pemicu |

## 3. Lokasi Skill per AI Agent

| AI agent | Scope user (semua project) | Scope project (satu repo) | Juga membaca |
|---|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` | plugin marketplace |
| OpenAI Codex (CLI, IDE, app) | `~/.agents/skills/` | `.agents/skills/` (dari folder kerja sampai root repo) | `/etc/codex/skills` (admin) |
| Gemini CLI | `~/.gemini/skills/` | `.gemini/skills/` | `~/.agents/skills/`, `.agents/skills/` (alias, menang di tier yang sama) |
| Google Antigravity (app) | `~/.gemini/config/skills/` | `.agents/skills/` | `.agent/skills/` (lama) |
| Antigravity CLI | `~/.gemini/antigravity-cli/skills/` | `.agents/skills/` | `~/.gemini/skills/` |
| OpenCode | `~/.config/opencode/skills/` | `.opencode/skills/` | `~/.claude/skills/`, `~/.agents/skills/` dan versi project-nya |
| GitHub Copilot / VS Code | `~/.copilot/skills/` | `.github/skills/` | `.claude/skills/`, `.agents/skills/` |
| Cursor | `~/.cursor/skills/` | `.cursor/skills/` | `.agents/skills/` |

> Lokasi di atas mengikuti dokumentasi resmi per November 2026 dan bisa berubah. Jika
> skill tidak terbaca, cek tautan dokumentasi di bagian 10, lalu sesuaikan `TARGETS`
> di `scripts/install_skills.py` (satu tempat untuk semua tim).

`~/` adalah folder home: `C:\Users\<nama>\` di Windows, `/Users/<nama>/` di macOS,
`/home/<nama>/` di Linux.

## 4. Instalasi per AI Agent

### 4.1 Claude Code

```bash
python scripts/install_skills.py --target claude                 # semua project
python scripts/install_skills.py --target claude --scope project --project-dir ../aplikasi-cuti
```

Claude memilih skill otomatis dari `description`; skill juga bisa dipanggil dengan
menyebut namanya di prompt.

### 4.2 Claude Desktop / claude.ai / Cowork

Skill di aplikasi Claude diunggah per skill sebagai file `.zip`:

```bash
python scripts/install_skills.py --zip dist/
```

Lalu buka pengaturan Skills di aplikasi Claude, pilih unggah skill, dan pilih
`dist/<nama-skill>.zip`. Ulangi setiap kali skill berubah versi. Untuk organisasi,
admin dapat menyediakan skill untuk seluruh anggota.

Catatan: skill dengan script (`doc-html-render`, katalog) butuh lingkungan yang bisa
menjalankan Python; di aplikasi Claude ini tersedia saat fitur eksekusi kode aktif.

### 4.3 OpenAI Codex

```bash
python scripts/install_skills.py --target codex                  # = ~/.agents/skills
```

Di Codex CLI atau IDE, jalankan `/skills` untuk melihat daftar, atau ketik `$` lalu
nama skill untuk memanggilnya secara eksplisit. Codex membaca perubahan otomatis;
jika tidak muncul, mulai ulang Codex.

### 4.4 Gemini CLI

```bash
python scripts/install_skills.py --target gemini
# atau, untuk pengembangan, tautkan langsung ke repo:
gemini skills link /path/ke/repo/skills
```

Perintah di sesi: `/skills list`, `/skills reload`, `/skills disable <nama>`.
Gemini meminta izin sebelum mengaktifkan skill.

### 4.5 Google Antigravity

```bash
python scripts/install_skills.py --target antigravity            # app (global)
python scripts/install_skills.py --target antigravity-cli        # CLI (global)
python scripts/install_skills.py --target agents --scope project --project-dir .   # workspace
```

Ketik `/<nama-skill>` di panel prompt untuk memanggil skill secara eksplisit.

### 4.6 OpenCode

```bash
python scripts/install_skills.py --target opencode
```

OpenCode juga membaca `~/.claude/skills` dan `~/.agents/skills`, jadi jika sudah
memasang target `claude` atau `agents`, langkah ini tidak wajib. Akses skill bisa
diatur per agent lewat `permission.skill` di `opencode.json`.

### 4.7 GitHub Copilot (VS Code) dan Cursor

```bash
python scripts/install_skills.py --target copilot cursor
```

Keduanya juga membaca `.agents/skills/` di project. Untuk tim, cara paling sederhana
adalah memasang skill ke project dengan `--scope project` lalu meng-commit foldernya.

### 4.8 Skill pihak ketiga (vendor)

```bash
python scripts/install_skills.py --target agents claude --include-vendor
```

### 4.9 Alternatif: GitHub CLI

Jika repo ini dipublikasikan di GitHub dan versi `gh` Anda sudah memiliki perintah
`gh skill`, skill dapat dipasang langsung dari repo:

```bash
gh skill install <owner>/<repo> product-prd --agent claude-code --scope user
```

## 5. Copy atau Link?

| Mode | Kelebihan | Kekurangan | Cocok untuk |
|---|---|---|---|
| `copy` (default) | Stabil; perubahan di repo tidak langsung terpakai sebelum dipasang ulang | Harus menjalankan install lagi setiap update | Pemakaian sehari-hari, tim |
| `link` | Perubahan di repo langsung terbaca | Skill setengah jadi ikut terbaca; di Windows butuh Developer Mode | Penulis skill saat mengembangkan |

## 6. Update dan Membersihkan Skill Lama

```bash
git pull
skill sync              # build → cek → preflight → install --prune
```

Agar otomatis setiap `git pull`: set `auto_sync_on_pull: true` di `skill.config.yaml`, lalu
`skill hooks install`.

`--prune` menghapus skill yang dulu dipasang script ini tetapi sudah tidak ada di
repo. **Skill lama hasil instal manual** (mis. `prd-baru`, `user-story`,
`architecture-dan-adr`) tidak dihapus otomatis: hapus manual dari folder agent.
Dua skill dengan fungsi sama membuat agent bingung memilih dan bisa memakai versi lama.

## 7. Pemeriksaan Otomatis

`scripts/skills_check.py` memeriksa tiga hal dan bisa menulis laporan (Markdown, JSON, HTML):

| Perintah | Yang diperiksa |
|---|---|
| `python scripts/skills_check.py install` | Per AI agent: skill terpasang, versi sama dengan repo, belum terpasang, versi lama (nama dari audit), duplikat, symlink rusak |
| `python scripts/skills_check.py content [folder ...]` | Isi skill: keamanan (perintah berbahaya, kredensial, prompt injection, karakter tersembunyi, script/biner) dan kesesuaian format |
| `python scripts/skills_check.py all --report reports/` | Keduanya, ditambah laporan `reports/skills-check.html` |

- `install_skills.py` otomatis menjalankan pemeriksaan keamanan sebelum memasang dan
  membatalkan instalasi jika ada temuan **HIGH** (lewati dengan `--allow-risky` setelah ditinjau).
- Periksa juga skill dari pihak luar sebelum dipakai:
  `python scripts/skills_check.py content path/ke/skill-baru`.
- Baris yang memang sah bisa ditandai `skills-check: ignore[ATURAN]` beserta alasannya.
- OpenCode dan GitHub Copilot membaca `~/.claude/skills` dan `~/.agents/skills` sekaligus;
  memasang ke keduanya menghasilkan duplikat identik (dilaporkan LOW). Jika ingin bersih,
  pengguna OpenCode/Copilot cukup memasang target `agents`.

## 8. Checklist Pasca-Instalasi

- [ ] Agent sudah dimulai ulang atau skill di-reload
- [ ] Agent bisa menyebut skill yang terpasang (tanya: "skill apa saja yang tersedia?")
- [ ] Prompt uji memicu skill yang benar (mis. "buatkan PRD untuk fitur pengingat invoice")
- [ ] Python dan paket `markdown` tersedia jika memakai `doc-html-render`
- [ ] Skill lama dengan fungsi sama sudah dihapus
- [ ] `python scripts/skills_check.py install` tidak menunjukkan kedaluwarsa, versi lama, atau HIGH
- [ ] Untuk tim: versi skill yang dipakai dicatat (lihat file `.installed-by-skills-repo`)

## 9. Troubleshooting

| Gejala | Penyebab umum | Solusi |
|---|---|---|
| Skill tidak muncul | Folder salah atau agent belum di-reload | Cek tabel bagian 3, mulai ulang agent |
| Skill tidak pernah terpicu | `description` tidak cocok dengan cara user meminta | Pakai nama skill di prompt; perbaiki `description` di repo |
| Skill lama yang terpakai | Ada skill duplikat (nama lama) | Hapus skill lama, jalankan `--prune` |
| `SKIP ... bukan dipasang script ini` | Folder dengan nama sama sudah ada | Periksa isinya; timpa dengan `--force` bila memang versi lama |
| Symlink gagal di Windows | Developer Mode mati | Aktifkan Developer Mode atau pakai mode `copy` |
| HTML tidak terbuat | Paket `markdown` belum terpasang | `pip install markdown` |
| Instalasi dibatalkan karena HIGH | Pemeriksaan keamanan menemukan pola berbahaya | Buka laporan `skills_check.py content --report reports/`, perbaiki, atau tinjau lalu `--allow-risky` |
| Diagram Mermaid tampil sebagai kode | Mermaid CLI tidak ada | `npm install -g @mermaid-js/mermaid-cli` |

## 10. Referensi Resmi

- Spesifikasi Agent Skills: <https://agentskills.io>
- OpenAI Codex skills: <https://developers.openai.com/codex/skills>
- Gemini CLI skills: <https://geminicli.com/docs/cli/using-agent-skills/>
- Google Antigravity skills: <https://antigravity.google/docs/skills>
- OpenCode skills: <https://opencode.ai/docs/skills>
