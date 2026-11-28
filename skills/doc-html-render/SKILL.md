---
name: doc-html-render
description: >-
  Render dokumen Markdown (PRD, user story, ADR, laporan, spesifikasi, catatan
  teknis) menjadi satu file HTML mandiri yang nyaman dibaca dan dibagikan:
  sidebar daftar isi otomatis (bab dan sub bab), tombol hamburger di dekat logo,
  tema terang/gelap, perbesar/perkecil huruf, layar penuh, dan cetak.
  Mendukung tema visual organisasi (mis. Dasa UI v2) lewat konfigurasi per
  project, ilustrasi SVG animasi, dan diagram Mermaid. Pakai setiap kali skill lain selesai menghasilkan dokumen untuk dibaca manusia, atau
  saat user minta dokumen "versi HTML", "bisa dibuka di browser", "rapi untuk
  dibagikan atau dicetak". Bukan untuk membangun website atau aplikasi web.
metadata:
  version: "1.2.0"
  status: active
  domain: doc
  type: tool
  phase: any
  roles: "tech-writer, product-manager, product-owner, architect, developer"
  tags: "html, render, output-format, toc, dark-mode, print, theme, svg, mermaid"
  inputs: "satu atau lebih file Markdown; opsional .doc-html-render.yaml di project"
  outputs: "file .html mandiri di samping file .md"
  dependencies: "Python 3.9+ dan paket markdown; Mermaid CLI (opsional); file .doc-html-render.yaml (opsional)"
  limitations: "Bukan pembuat website; font web butuh internet; diagram Mermaid butuh mmdc"
  example: "Jadikan docs/prd/cuti.md versi HTML yang bisa dicetak"
  last-reviewed: "2026-11-28"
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
- **Struktur heading menentukan navigasi.** Sidebar dibangun otomatis dari `##`
  (bab) dan `###` (sub bab). Gunakan satu `#` sebagai judul dokumen.

## Cara Pakai

1. Pastikan dokumen Markdown sudah final dan heading-nya rapi.
2. Jalankan renderer dari folder skill ini:

   ```bash
   python <folder-skill>/scripts/render_html.py docs/prd/cuti.md --logo-text PRD
   # hasil: docs/prd/cuti.html
   ```

3. Laporkan path `.md` dan `.html` ke user.

| Opsi | Fungsi | Default |
|---|---|---|
| `--logo-text` | Teks badge logo, singkatan jenis dokumen (`PRD`, `US`, `ADR`) | `DOC` |
| `--logo` | File logo (svg/png) yang disematkan ke HTML | tidak ada |
| `-o`, `--output` | Path HTML tujuan (hanya untuk satu input) | di samping `.md` |
| `--lang` | Atribut bahasa halaman | `id` |
| `--theme` | Tema visual: nama di `assets/themes/` (`dasa-ui-v2`) atau path `.css` | `default` |
| `--web-fonts` | Muat font web milik tema (butuh internet saat dibuka) | mati |
| `--template` | Template HTML milik project | `assets/template.html` |
| `--list-themes` | Tampilkan tema yang tersedia | |

## Aturan Tampilan per Project (Tema & Branding)

Skill ini netral; aturan gaya ditetapkan oleh project, bukan oleh skill. Letakkan
`.doc-html-render.yaml` di root repo project (contoh:
`assets/examples/doc-html-render.example.yaml`):

```yaml
project: Aplikasi Cuti     # nama proyek di footer sidebar (default: nama folder repo)
project_version: 1.4.0     # opsional; default dari VERSION/pyproject.toml/package.json/pubspec.yaml
theme: dasa-ui-v2          # semua dokumen project memakai gaya Dasa UI v2
logo: docs/assets/logo.svg
logo_text: DOC
web_fonts: false
lang: id
```

Renderer mencari file ini dari folder dokumen ke atas sampai root git. Prioritas:
opsi command line > file konfigurasi > default. Karena itu skill lain cukup memanggil
renderer dengan `--logo-text`, dan tema serta logo project ikut otomatis.

| Tema | Isi |
|---|---|
| `default` | Netral, biru, font sistem |
| `dasa-ui-v2` | Token Dasa UI v2: navy `#00092C`/`#142B4F`, biru `#086AD8`, oranye `#FF5F00`, latar `#FFFAF7`; dark mode navy; Montserrat (heading), DM Sans (UI), Roboto (isi) |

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
  eksternal tidak disematkan dan renderer memberi catatan.

## Jika Renderer Tidak Bisa Dijalankan

- **Paket `markdown` belum ada**: `pip install markdown`, lalu ulangi.
- **Tidak ada Python atau shell**: salin `assets/template.html`, isi placeholder
  dengan nilai yang sesuai, dan tulis isi dokumen sebagai HTML semantik
  (`h1`, `h2`, `h3`, `p`, `ul`, `table`). Sidebar dan pembungkus tabel dibuat oleh
  JavaScript di template, jadi tidak perlu ditulis manual.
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
| Cetak | Toolbar dan sidebar disembunyikan, warna terang, tabel dan kode tidak terpotong |

## Kontrak Template

Template alternatif wajib memiliki semua placeholder berikut, karena renderer
menolak template yang tidak lengkap:

`{{LANG}}` `{{TITLE}}` `{{LOGO}}` `{{SOURCE}}` `{{GENERATED}}` `{{VERSION}}` `{{CONTENT}}`

Placeholder opsional: `{{HEAD_EXTRA}}` (font web), `{{THEME_CSS}}` (isi tema),
`{{PROJECT_INFO}}` (blok info proyek di sidebar), dan `{{PROJECT_LINE}}` (info proyek di footer).

Ubah warna dan tipografi lewat tema (lihat di atas), bukan dengan mengedit template.
Perubahan tampilan menaikkan versi minor skill; perubahan placeholder menaikkan
versi major karena memutus template milik project.
