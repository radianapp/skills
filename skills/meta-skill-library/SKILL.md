---
name: meta-skill-library
description: >-
  Kelola pustaka Agent Skills milik user dari project mana pun lewat CLI
  pustaka itu (skill_cli.py di $SKILLS_HOME): cari, lihat, buat, ubah,
  pensiunkan, periksa keamanan, dan pasang ulang skill ke AI agent. Pakai saat
  user meminta membuat skill baru, memperbaiki atau menambah aturan di skill,
  menghapus atau mengganti skill, memasang atau menyinkronkan skill, mencari
  skill yang cocok, atau bertanya skill apa saja yang dimiliki, termasuk saat
  user sedang bekerja di project lain. Mencegah agen mengedit salinan
  terpasang di folder agent (mis. ~/.agents/skills, ~/.claude/skills) yang
  akan tertimpa saat sinkronisasi berikutnya.
metadata:
  version: "1.0.0"
  status: active
  domain: meta
  type: meta
  phase: any
  roles: "developer, lead-agent, architect, product-manager"
  tags: "skills, library, cli, install, sync, retire, governance, skills-home"
  inputs: "permintaan user tentang skill; variabel lingkungan SKILLS_HOME"
  outputs: "perubahan di repo sumber skill, laporan validasi, rencana dry-run, skill terpasang ulang"
  requires: ""
  next: ""
  dependencies: "Repo pustaka skill dengan scripts/skill_cli.py; Python 3.9+ dan pyyaml; SKILLS_HOME menunjuk ke repo itu"
  limitations: "Tidak mengubah skill pihak ketiga di vendor/; operasi yang mengubah atau menghapus selalu lewat dry-run dan konfirmasi user"
  example: "Tambahkan aturan aria-label untuk tombol ikon di skill stack-dasa-ui"
  last-reviewed: "2026-11-28"
---

# Skill Library

Skill ini membuat agen di project mana pun bisa mengelola pustaka skill user
dengan benar: semua perubahan masuk ke **repo sumber** lewat CLI-nya, bukan ke
salinan terpasang di folder agent.

## Prinsip

1. **Satu sumber kebenaran.** Skill yang dipakai agent (`~/.agents/skills`,
   `~/.claude/skills`, `~/.gemini/...`, `.agents/skills` di project) adalah
   *salinan hasil instalasi*. Jangan mengedit salinan itu; perubahan hilang saat
   `skill sync` berikutnya. Edit sumbernya di `$SKILLS_HOME/skills/<nama>/`.
2. **Lewat CLI, bukan manual.** Gunakan `skill_cli.py` untuk validasi, build,
   pensiun, dan instalasi. Jangan `rm -rf` folder skill, jangan menyalin folder
   skill sendiri ke folder agent.
3. **Dry-run dulu, lalu tanya.** Untuk perintah yang mengubah atau menghapus
   (`retire`, `restore`, `install`, `sync`, `vendor add/update`, `tooling update`,
   `home --apply`, `init`): jalankan dengan `--dry-run`, tunjukkan rencananya ke
   user, dan baru jalankan dengan `--yes` setelah user setuju di percakapan.
4. **Ikuti aturan repo pustaka.** Baca `$SKILLS_HOME/AGENTS.md` sebelum mengubah
   skill; aturan di sana (penamaan, bahasa, versi, eval) berlaku.
5. **Permintaan user menang.** Bila user secara eksplisit meminta cara lain,
   ikuti, tetapi sebutkan risikonya dalam satu kalimat.

## Langkah 1: Temukan pustaka

1. Baca variabel `SKILLS_HOME`:
   - Bash/zsh: `echo "$SKILLS_HOME"`
   - PowerShell: `$env:SKILLS_HOME`
   - cmd: `echo %SKILLS_HOME%`
2. Bila kosong, cek penanda di salinan terpasang:
   `~/.agents/skills/<nama>/.installed-by-skills-repo` berisi baris `source=`
   (path sumber) dan `repo=` (nama repo). Folder induk dari `skills/` di path
   itu adalah repo pustaka.
3. Bila tetap tidak ketemu, tanyakan path repo pustaka ke user. Sarankan
   `python <repo>/scripts/skill_cli.py home --apply` agar lain kali otomatis.
4. Simpan perintah dasar untuk sesi ini:
   `CLI="python $SKILLS_HOME/scripts/skill_cli.py"` (Windows:
   `python "$env:SKILLS_HOME\scripts\skill_cli.py"`). Pakai `py -3` bila
   `python` tidak ada.

Bila user punya lebih dari satu repo (repo inti dan repo overlay organisasi,
lihat `$CLI doctor` baris *Repo* dan *Upstream*), tentukan repo yang tepat:
skill generik ke repo inti, skill khas organisasi atau project ke repo overlay.
Bila ragu, tanyakan.

## Langkah 2: Petakan permintaan ke perintah

| Permintaan user | Perintah |
|---|---|
| "skill apa saja yang saya punya", "ada skill untuk X?" | `$CLI list`, `$CLI search <kata>` |
| "jelaskan skill X" | `$CLI info <nama>` |
| "buat skill baru untuk ..." | `$CLI new <nama> --description "..." --dry-run`, lalu tanpa `--dry-run` setelah setuju; isi SKILL.md (lihat Langkah 3) |
| "perbaiki / tambahkan aturan di skill X" | edit `$SKILLS_HOME/skills/X/` (Langkah 3) |
| "hapus skill X", "skill X sudah tidak dipakai" | `$CLI retire X --no-replacement --dry-run` → konfirmasi → ulangi dengan `--yes` |
| "ganti skill X dengan Y" | `$CLI retire X --replaced-by Y --dry-run` → konfirmasi → `--yes` |
| "kembalikan skill X" | `$CLI restore X --dry-run` → konfirmasi → `--yes` |
| "pasang / perbarui skill di AI saya" | `$CLI sync --dry-run` → konfirmasi → `$CLI sync --yes` |
| "cek skill aman / instalasi benar?" | `$CLI check all --report` (laporan di `reports/`); sebelum instal: `$CLI check preflight` |
| "cari skill dari luar" | `$CLI find <kata>`; skill pihak ketiga masuk lewat `$CLI vendor add ... --dry-run` |
| "uji skill X" | `$CLI eval X` |

Nama perintah dan opsi bisa berubah; bila ragu, jalankan `$CLI --help` atau
`$CLI <perintah> --help` lebih dulu, jangan menebak.

## Langkah 3: Mengubah atau membuat skill

1. Buka `$SKILLS_HOME/skills/<nama>/SKILL.md` (bukan salinan terpasang).
   Bila skill itu ada di `vendor/`, jangan edit: tawarkan membuat skill sendiri
   atau overlay.
2. Lakukan perubahan sekecil mungkin yang memenuhi permintaan. Tulis dalam
   bahasa yang dipakai repo (lihat AGENTS.md repo pustaka).
3. Naikkan `metadata.version` (SemVer): patch untuk perbaikan kata atau contoh,
   minor untuk aturan atau kemampuan baru, major bila perilaku lama berubah atau
   input/output berganti. Perbarui `last-reviewed` ke tanggal hari ini.
4. Bila repo punya `CHANGELOG.md`, tambahkan satu baris di bagian yang belum
   dirilis.
5. Jalankan pemeriksaan dan laporkan hasilnya:
   - `python $SKILLS_HOME/scripts/skills_check.py content skills/<nama>`
     (atau `$CLI check content` untuk semua skill)
   - `python $SKILLS_HOME/scripts/skills_catalog.py validate`
   - `$CLI build`
6. Perbaiki error sebelum lanjut. Temuan keamanan HIGH berarti berhenti dan
   jelaskan ke user.
7. **Tawarkan** `$CLI sync` agar AI user memakai versi baru. Jangan jalankan
   instalasi tanpa persetujuan.

Untuk skill baru, ikuti juga praktik pembuatan skill yang baik: deskripsi
memuat *apa* dan *kapan dipakai*, isi di bawah 500 baris, detail panjang ke
`references/`, dan tambahkan minimal satu eval bila repo memakai eval.

## Langkah 4: Laporkan

Tutup dengan ringkasan pendek: file yang diubah (path di repo sumber), versi
lama → baru, hasil validasi, dan perintah yang menunggu persetujuan user
(misalnya sync). Contoh:

```yaml
handoff:
  skill: meta-skill-library
  repo: radian-skills
  changed: [skills/stack-dasa-ui/SKILL.md]
  version: "1.0.0 -> 1.1.0"
  checks: {content: OK, validate: OK, build: OK}
  pending: ["skill sync (menunggu persetujuan)"]
```

## Yang tidak dilakukan skill ini

- Mengedit, menghapus, atau menyalin folder di direktori skill agent.
- Menghapus skill permanen; pensiun selalu lewat `retire` (bisa dipulihkan).
- Mengubah konfigurasi AI agent di luar instalasi skill.

Detail tambahan: [references/troubleshooting.md](references/troubleshooting.md).
