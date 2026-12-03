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

## Skill terpasang berbeda dari sumber padahal belum ada yang menjalankan sync

Kemungkinan salinan terpasang diedit tangan atau ada repo lain yang memasangnya. Jalankan
`python scripts/library_probe.py drift $SKILLS_HOME`: status `DIEDIT` = isi berbeda dengan versi
tidak lebih lama dari sumber; `milik repo lain` = bukan urusan repo ini. Jangan memperbaiki dengan
mengedit salinan; pindahkan perubahan yang benar ke sumber lalu sync.

## `skill eval` gagal di Windows dengan "scaffold failed" atau "sandbox required"

Test case dengan `place-files.sh` butuh bash (pasang Git for Windows atau WSL), dan Bash tidak diberikan
ke eval di Windows karena sandbox belum aktif. Cek `eval_allow_tools` di `skill.config.yaml` dan
`skill eval <nama> --dry-run` untuk melihat perintah yang akan dijalankan. `eval` memakai model berbayar
dan menjalankan kode skill; jalankan hanya atas persetujuan.

## Skill yang di-retire masih terpasang di AI

Itu normal untuk status `deprecated` (masa transisi). Untuk menghapusnya dari AI: `retire ... --archive`,
lalu `sync` (prune). Periksa dengan `sync --dry-run` dan cari baris `PRUNE`.
