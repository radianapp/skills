---
name: doc-html-render
description: >-
  Render dokumen Markdown (PRD, user story, ADR, laporan, spesifikasi, catatan
  teknis) menjadi satu file HTML mandiri yang nyaman dibaca dan dibagikan:
  sidebar daftar isi otomatis (bab dan sub bab), tombol hamburger di dekat logo,
  tema terang/gelap, perbesar/perkecil huruf, layar penuh, dan cetak.
  Mendukung tema visual organisasi (mis. Dasa UI v3) lewat konfigurasi per
  project, ilustrasi SVG animasi, dan diagram Mermaid. Pakai setiap kali skill lain selesai menghasilkan dokumen untuk dibaca manusia, atau
  saat user minta dokumen "versi HTML", "bisa dibuka di browser", "rapi untuk
  dibagikan atau dicetak", atau ingin memastikan HTML tidak basi terhadap
  Markdown-nya (mode --check untuk CI). Konten aktif dari Markdown dibuang dan
  halaman membawa CSP sendiri. Bukan untuk membangun website atau aplikasi web.
metadata:
  version: "1.5.0"
  status: active
  domain: doc
  type: tool
  phase: any
  roles: "tech-writer, product-manager, product-owner, architect, developer"
  tags: "html, render, output-format, toc, dark-mode, print, theme, svg, mermaid, csp, favicon"
  inputs: "file atau folder Markdown; opsional .doc-html-render.yaml di project"
  outputs: "file .html mandiri di samping file .md atau di folder output_dir (mis. docs/_html/)"
  dependencies: "Python 3.9+ dan paket markdown; Mermaid CLI (opsional); file .doc-html-render.yaml (opsional)"
  limitations: "Bukan pembuat website; font web butuh internet; diagram Mermaid butuh mmdc; gambar dari URL eksternal tidak dimuat, diganti tautan (CSP img-src data:). Diuji di Linux dengan Python-Markdown 3.11 dan Chromium; belum di Windows, Firefox, atau Safari."
  example: "Jadikan docs/plan/ versi HTML di docs/_html/ lengkap dengan favicon dan tombol salin kode"
  last-reviewed: "2026-12-31"
---

# Doc HTML Render

Mengubah dokumen Markdown menjadi HTML yang siap dibaca, dibagikan, dan dicetak,
dengan tampilan yang sama untuk semua dokumen.

## Prinsip

- **Markdown adalah sumber kebenaran, HTML adalah hasil render.** Markdown mudah
  di-diff di git, dibaca agen lain dengan token lebih sedikit, dan diproses skill
  berikutnya (handoff). HTML untuk manusia. Jangan edit HTML secara manual: ubah
  `.md`, lalu render ulang, supaya keduanya tidak pernah berbeda isi.
- **Mandiri dan offline.** Tanpa CDN, font eksternal, atau tracker. File bisa
  dilampirkan di email, disimpan sebagai arsip audit, dan dibuka tanpa internet.
- **Dokumen bisa berasal dari agen atau orang lain, jadi diperlakukan sebagai tidak tepercaya.**
  Markdown meloloskan HTML mentah dan atribut (`{onclick=...}` lewat attr_list). Renderer
  membuang `<script>`, atribut `on*`, URL `javascript:`, serta `iframe`/`object`/`embed`/`meta`/
  `base`/`form`, lalu memasang CSP di halaman: hanya script viewer milik template (hash sha256)
  yang boleh jalan, gambar hanya `data:`. Jangan melonggarkan CSP demi widget pihak ketiga.
- **Struktur heading menentukan navigasi.** Sidebar dibangun otomatis dari `##`
  (bab) dan `###` (sub bab). Gunakan satu `#` sebagai judul dokumen.

## Cara Pakai

1. Pastikan dokumen Markdown sudah final dan heading-nya rapi.
2. Jalankan renderer dari folder skill ini:

   ```bash
   python <folder-skill>/scripts/render_html.py docs/prd/cuti.md --logo-text PRD
   # hasil: docs/prd/cuti.html
   ```

3. Baca baris `catatan:` dari renderer (gambar hilang, Mermaid gagal, konten aktif dibuang) dan
   sampaikan ke user. Laporkan path `.md` dan `.html`.
4. Perubahan isi selalu lewat `.md` lalu render ulang; jangan mengedit `.html`. Di CI atau
   sebelum commit: `render_html.py docs --check` keluar 1 bila ada HTML yang basi.

| Opsi | Fungsi | Default |
|---|---|---|
| `--logo-text` | Teks badge logo, singkatan jenis dokumen (`PRD`, `US`, `ADR`), juga fallback favicon | `DOC` |
| `--logo` | File logo (svg/png) yang disematkan ke HTML | tidak ada |
| `--favicon` | File favicon (svg/png) disematkan sebagai data URI offline | SVG monogram `logo_text` |
| `--home` | Tautan balik di header (mis. `README.html`, atau `none` untuk mematikan) | otomatis jika `README.html` ada |
| `-o`, `--output` | Path HTML tujuan (hanya untuk satu input) | di samping `.md` |
| `--output-dir` | Folder tujuan seluruh file HTML (mis. `docs/_html`), kompatibel dengan `--check` | di samping `.md` |
| `--lang` | Atribut bahasa halaman | `id` |
| `--theme` | Tema visual: nama di `assets/themes/` (`dasa-ui-v3`, `dasa-ui-v2`) atau path `.css` | `default` |
| `--web-fonts` | Muat font web milik tema (butuh internet saat dibuka) | mati |
| `--template` | Template HTML milik project | `assets/template.html` |
| `--list-themes` | Tampilkan tema yang tersedia | |
| `--check` | Tidak menulis; keluar 1 bila HTML basi atau belum ada (abaikan waktu render) | mati |
| input berupa folder | Render semua `.md` di dalamnya (lewati `.git`, `node_modules`, `venv`, `vendor`) | |
| `SOURCE_DATE_EPOCH` (env) | Waktu render tetap, hasil identik byte demi byte | waktu sekarang |

Kode keluar 0 bila semua berhasil, 1 bila ada file yang tidak ditemukan atau basi (`--check`).

## Aturan Tampilan per Project (Tema & Branding)

Skill ini netral; aturan gaya ditetapkan oleh project, bukan oleh skill. Letakkan
`.doc-html-render.yaml` di root repo project (contoh:
`assets/examples/doc-html-render.example.yaml`):

```yaml
project: Aplikasi Cuti      # nama proyek di footer sidebar (default: nama folder repo)
project_version: 1.4.0      # opsional; default dari VERSION/pyproject.toml/package.json/pubspec.yaml
theme: dasa-ui-v3           # semua dokumen project memakai gaya Dasa UI v3
logo: docs/assets/logo.svg
logo_text: DOC
favicon: docs/assets/favicon.svg
output_dir: docs/_html      # opsional; pisahkan HTML hasil render ke folder yang diabaikan Git
home: README.html           # opsional; set 'none' untuk menyembunyikan tautan balik
web_fonts: false
lang: id
```

Renderer mencari file ini dari folder dokumen ke atas sampai root git. Prioritas:
opsi command line > file konfigurasi > default. Karena itu skill lain cukup memanggil
renderer dengan `--logo-text`, dan tema serta logo project ikut otomatis.

| Tema | Isi |
|---|---|
| `default` | Netral, biru, font sistem |
| `dasa-ui-v3` | Tema Dasa UI v3 (rekomendasi): warna merek Dasa (navy `#00092C`/`#142B4F`, biru `#086AD8`, oranye `#FF5F00`, latar `#FFFAF7`; dark mode `#05081C`–`#1E3159`); Plus Jakarta Sans (display), Inter (UI dan isi), JetBrains Mono (kode), sesuai skill `stack-dasa-ui` |
| `dasa-ui-v2` | Warisan v2: palet sama dengan DM Sans (heading dan UI) dan Roboto (isi) |

**Menambah tema organisasi lain**: buat `assets/themes/<nama>.css` yang hanya
menimpa CSS variables (`--bg`, `--fg`, `--heading`, `--accent`, `--logo-bg`,
`--font-*`, dll.) untuk `:root` dan `[data-theme="dark"]`. Font web dicantumkan
lewat komentar `@fonts <url>`. Tema tidak boleh memuat komponen atau JavaScript.

## Ilustrasi dan Diagram

- **Ilustrasi konsep** (alur, siklus status, urutan): SVG animasi di
  `docs/<jenis>/img/`, ditautkan dengan `![alt](img/nama.svg)`. Renderer
  meng-inline SVG sehingga warna tema dan animasi ikut berjalan. Ikuti aturan di
  `references/svg-illustration.md`; contoh siap pakai di
  `assets/examples/alur-animasi.svg`.
- **Diagram teknis** (C4, ERD, sequence): blok ` ```mermaid ` di Markdown.
  Renderer mengubahnya menjadi SVG jika Mermaid CLI (`mmdc`) terpasang; jika tidak,
  diagram tampil sebagai kode dan renderer memberi catatan.
- Gambar lokal lain (PNG, JPG) disematkan sebagai data URI. Gambar dari URL
  eksternal tidak dimuat (bisa menjadi pelacak); renderer menggantinya dengan tautan
  `[gambar: alt]` dan memberi catatan.

## Jika Renderer Tidak Bisa Dijalankan

- **Paket `markdown` belum ada**: `pip install markdown`, lalu ulangi.
- **Tidak ada Python atau shell**: salin `assets/template.html`, isi placeholder
  dengan nilai yang sesuai, dan tulis isi dokumen sebagai HTML semantik
  (`h1`, `h2`, `h3`, `p`, `ul`, `table`) tanpa script atau atribut `on*`. Kosongkan
  `{{CSP}}` hanya bila tidak bisa menghitung hash, dan sebutkan bahwa halaman itu tanpa CSP.
  Sidebar dan pembungkus tabel dibuat oleh JavaScript di template.
- **Tidak ada filesystem**: berikan Markdown di balasan dan sebutkan bahwa HTML
  belum dibuat.

## Fitur Halaman

| Fitur | Perilaku |
|---|---|
| Sidebar daftar isi | Otomatis dari `##`/`###`, bab yang sedang dibaca disorot dengan latar (tanpa garis tepi) |
| Info proyek (bawah sidebar) | Nama proyek, versi proyek, versi + status dokumen (dari tabel metadata `Version`/`Status`), waktu render; juga dicetak di footer halaman |
| Hamburger (di dekat logo) | Desktop: sembunyikan/tampilkan sidebar (diingat). Mobile: sidebar overlay, tutup dengan klik di luar atau `Esc` |
| Tema terang/gelap | Awalnya mengikuti preferensi OS, pilihan disimpan di browser |
| Ukuran huruf | `A−` / `A+` dari 80% sampai 150%, klik persentase untuk reset |
| Layar penuh | Fullscreen API; tombol disembunyikan jika browser tidak mendukung |
| Cetak | Toolbar, sidebar, tautan balik, dan tombol salin disembunyikan; warna terang; tabel/kode tidak terpotong |
| Favicon offline | Disematkan sebagai `data:` URI dari `favicon:` (atau fallback monogram `logo_text`) |
| Tombol salin kode | Tombol `Salin` di pojok kanan atas setiap blok kode (umpan balik `Tersalin`, patuh CSP hash) |
| Tautan balik `← README` | Tampil otomatis di header bila `README.html` ada di folder output atau diatur lewat `home:` |
| Ilustrasi SVG | Animasi berjalan; berhenti bila pembaca memilih *reduce motion* |

Semua fitur di atas diuji di Chromium lewat `file://` (2026-12-03): daftar isi dan sorotan,
tabel dibungkus, tema, ukuran huruf, dan sidebar tersimpan setelah reload, overlay mobile
ditutup `Esc`, mode cetak menyembunyikan toolbar, animasi SVG berhenti dengan reduced motion,
dan script yang disisipkan ke HTML hasil render diblokir CSP tanpa mengganggu viewer.

## Kontrak Template

Template alternatif wajib memiliki semua placeholder berikut, karena renderer
menolak template yang tidak lengkap:

`{{LANG}}` `{{TITLE}}` `{{LOGO}}` `{{SOURCE}}` `{{GENERATED}}` `{{VERSION}}` `{{CONTENT}}`

Placeholder opsional: `{{CSP}}` (meta CSP; letakkan sebelum script pertama, bila tidak ada
renderer menyisipkannya tepat setelah `<head>`), `{{FAVICON}}` (`<link rel="icon">` data URI),
`{{HOME_LINK}}` (tautan balik `← README` di header), `{{HEAD_EXTRA}}` (font web), `{{THEME_CSS}}`
(isi tema), `{{PROJECT_INFO}}` (blok info proyek di sidebar), dan `{{PROJECT_LINE}}` (info
proyek di footer). Hash CSP dihitung dari script inline template, jadi template boleh punya
script sendiri; isi dokumen tidak pernah ikut di-hash.

Ubah warna dan tipografi lewat tema (lihat di atas), bukan dengan mengedit template.
Perubahan tampilan menaikkan versi minor skill; perubahan placeholder menaikkan
versi major karena memutus template milik project.

Di toolbar ada tombol Markdown yang digunakan untuk konversi dari file HTML ini ke format Markdown. Teks Markdown ini bisa di-download atau preview di kotak dialog dengan RichText.

## Handoff

Skill lain yang menghasilkan dokumen cukup menutup pekerjaannya dengan:

```yaml
doc_html_render_handoff:
  sources: [<path .md>]
  outputs: [<path .html>]
  theme: <nama tema>
  notes: [<baris catatan renderer: gambar hilang, Mermaid gagal, konten aktif dibuang>]
  check: <hasil render_html.py --check bila dijalankan>
```
