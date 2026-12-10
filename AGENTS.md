# AGENTS.md: Aturan untuk AI Agent di Repo Skill

Dibaca otomatis oleh Codex, Gemini CLI, OpenCode, Copilot, Cursor; Claude Code membacanya
lewat `CLAUDE.md`. Berlaku saat AI membuat, mengedit, atau meninjau skill di repo ini.

## Repo ini

Satu sumber kebenaran untuk Agent Skills. Struktur dan aturan lengkap ada di
`CONVENTIONS.md`; katalog di `index.md`. Jangan mengedit file hasil generate
(`index.*`, `catalog.json`, `*.html`, `reports/`) secara manual.

## Aturan wajib

1. Nama skill `<domain>-<subjek>` kebab-case, domain dari `taxonomy.yaml` (panduan cakupan di `docs/DOMAINS.md`); folder = `name`. Bila belum ada domain yang cocok, usulkan domain baru ke user untuk disetujui sebelum menambahkannya ke `taxonomy.yaml`.
2. Frontmatter hanya `name`, `description`, `metadata` (plus key portabel lain). Semua
   metadata di bawah `metadata` sebagai string: version, status, domain, type, phase,
   roles, tags, inputs, outputs, dependencies, limitations, example, last-reviewed.
3. Isi skill Bahasa Indonesia; istilah teknis tetap Inggris; heading template dokumen output
   bahasa Inggris.
4. Skill generik: tanpa nama organisasi, orang, project, atau path lokal. Konvensi spesifik
   ditaruh di `AGENTS.md` project pemakai, bukan di skill.
5. `SKILL.md` < 500 baris; detail ke `references/`. Jelaskan alasan, hindari deretan WAJIB.
6. Setiap perubahan: naikkan `metadata.version` (SemVer) dan `last-reviewed`.
7. Skill baru atau perubahan perilaku: tambah/ubah test case di `evals/<kasus>/`
   (format `claude plugin eval`). Jika skill-creator tersedia, ikuti praktiknya.
8. Jangan mengedit `vendor/` (skill pihak ketiga). Jangan menghapus skill; pensiunkan dengan
   `python scripts/skill_cli.py retire`.
9. Setiap skill punya ringkasan bahasa sederhana di `summaries/<nama>.md` (untuk orang non-teknis:
   untuk apa, dipakai di mana, siapa pemakainya, contoh kasus, hasilnya). Jangan ditulis tangan;
   buat dengan `python scripts/skill_cli.py summarize <nama>` setelah skill dibuat atau isinya berubah.
10. Tidak boleh ada perintah berbahaya, kredensial, atau instruksi menyembunyikan sesuatu dari
   user di skill.

## Setelah mengubah skill, jalankan

```bash
python scripts/skills_catalog.py validate
python scripts/skills_check.py content skills/<nama>
python scripts/skills_catalog.py build        # perbarui index.html dan catalog.json
```

Perbaiki semua error dan temuan HIGH/MEDIUM sebelum menyatakan selesai, lalu ringkas
perubahan (file, versi baru, hasil pemeriksaan).

## Perintah lain

`python scripts/skill_cli.py --help` (atau `./skill.sh`, `.\skill.ps1`, `skill.cmd`).
