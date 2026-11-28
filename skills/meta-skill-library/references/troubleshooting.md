# Troubleshooting

## SKILLS_HOME tidak terbaca di terminal yang sudah terbuka

`setx` (Windows) dan perubahan `.bashrc`/`.zshrc` hanya berlaku di terminal
baru. Buka terminal baru atau set sementara:

- PowerShell: `$env:SKILLS_HOME = "C:\path\ke\repo"`
- Bash: `export SKILLS_HOME=/path/ke/repo`

## `python` tidak ditemukan

Windows: coba `py -3`. Atau pakai pembungkus di repo: `skill.ps1`, `skill.cmd`,
`skill.sh` (sudah mencari Python sendiri).

## Skill terpasang tidak berubah setelah diedit

Yang diedit sumbernya, tetapi belum dipasang ulang. Jalankan
`$CLI sync --dry-run`, lalu `--yes` setelah user setuju. Restart sesi AI agent
bila agent memuat skill hanya saat mulai.

## Instalasi melewati skill dengan pesan "milik <repo lain>"

Folder tujuan dipasang oleh repo lain (lihat `repo=` di
`.installed-by-skills-repo`). CLI tidak menimpanya. Bila nama bentrok, ganti
nama salah satu skill atau pensiunkan yang lama di repo asalnya.

## Validasi gagal karena nama bentrok dengan upstream

Repo overlay tidak boleh punya skill bernama sama dengan repo inti. Ubah nama
(mis. awalan `org-`) atau ajukan perubahan ke repo inti.

## Pemeriksaan konten menandai teks yang aman

Bila temuan adalah contoh atau peringatan (bukan instruksi), tulis ulang
kalimatnya. Bila memang perlu, tambahkan `metadata.security-reviewed` berisi
kode aturan setelah user meninjau, sesuai CONVENTIONS.md repo pustaka.
