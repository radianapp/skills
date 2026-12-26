---
name: tool-radian-design
description: Pakai Radian Design (CLI radian-design dan Local Web Studio) untuk merancang, mengaudit kontras WCAG, menghasilkan OKLCH ramp, menguji Specimen Canvas, dan mengekspor DESIGN.md ke token kode (theme.css, dasa-ui, tailwind, tokens.json) secara lokal tanpa Node.js. Pakai saat user menyebut radian-design, minta validasi atau auto-fix kontras WCAG pada DESIGN.md, ingin mengekspor DESIGN.md ke Dasa UI/Tailwind/CSS/W3C tokens, ingin mengekstrak draf DESIGN.md dari screenshot lewat Studio lokal, atau menjembatani hasil Google Stitch ke radian-kit. Bukan untuk menyusun prompt redesign Google Stitch (pakai design-stitch), wireframe formal lintas tim (pakai design-wireframe-spec), atau menulis kode komponen UI produksi (pakai stack-dasa-ui atau stack-flutter).
metadata:
  version: "0.1.0"
  status: active
  domain: tool
  type: tool
  phase: design
  roles: "designer, developer, architect"
  tags: "radian-design, design-md, oklch, wcag, design-system, dasa-ui, tailwind, tokens"
  inputs: "Berkas DESIGN.md, theme.css, tokens.json, warna primer/netral, atau screenshot referensi UI beserta target stack ekspor"
  outputs: "Laporan audit skema dan kontras WCAG, berkas DESIGN.md tervalidasi, serta berkas token hasil ekspor (dasa-ui, theme.css, tailwind.theme.json, atau tokens.json)"
  dependencies: "radian-design CLI (uv tool install radian-design, Python 3.11+)"
  limitations: "Fokus pada validasi, studio visual lokal, dan kompilasi token DESIGN.md (v0.1); belum mencakup codebase drift audit atau MCP server (rencana v0.2), dan tidak menulis markup komponen UI produksi"
  example: "Audit kontras WCAG pada DESIGN.md proyek ini dengan radian-design lint --fix lalu ekspor tokennya ke format Dasa UI"
  last-reviewed: "2026-12-26"
---

# Tool: Pakai Radian Design

`radian-design` adalah *Local-First Visual Design System Studio*, compiler token OKLCH, dan auditor kontras WCAG berbasis Python untuk format terbuka `DESIGN.md` tanpa dependensi Node.js.

## Batas Peran di Ekosistem Desain → Kode

Agar tidak tumpang tindih dengan skill lain, ikuti alur serah terima berikut:

1. **Eksplorasi layar / redesign (`design-stitch`)**: Gunakan Google Stitch untuk merancang visual layar dan mengekspor `DESIGN.md` awal.
2. **Validasi, kalibrasi warna & kompilasi token (`tool-radian-design`)**: Gunakan `radian-design` untuk mengaudit skema & kontras WCAG AA/AAA, merapikan OKLCH ramp Light/Dark, menguji di Specimen Canvas, lalu mengekspor ke `DESIGN.md`, `dasa-ui`, `theme.css`, `tailwind`, atau `tokens.json`.
3. **Sinkronisasi ke proyek & AI agent (`tool-radian-kit-use`)**: Gunakan `kit design sync` (dan MCP `get_design_md`) agar `DESIGN.md` dan `AGENTS.md` proyek terbarui.
4. **Implementasi komponen UI (`stack-dasa-ui`, `stack-flutter`, dll.)**: Tulis markup/kode komponen memakai token hasil ekspor tanpa menebak warna hex mentah.

## Prinsip

1. **Audit dulu sebelum ekspor.** Jalankan `radian-design lint` pada `DESIGN.md` sebelum mengekspor ke CSS/Tailwind/Dasa UI agar kontras yang gagal (< 4.5:1) terdeteksi sejak awal.
2. **Konfirmasi sebelum `--fix` menimpa berkas.** Perintah `radian-design lint --fix` menulis ulang berkas `DESIGN.md` langsung di tempat; pastikan berkas sudah di-commit di Git atau minta persetujuan user lebih dulu.
3. **Tetap lokal dan aman.** Local Web Studio hanya mengikat ke `127.0.0.1`. Jangan pernah menyimpan API key Vision AI (BYOK) ke dalam repositori proyek atau `DESIGN.md`.
4. **Hormati hak cipta saat ekstraksi gambar.** Alur *Image-to-DESIGN.md* di Studio hanya mengekstrak abstraksi palet warna dan proporsi visual, bukan logo, aset, atau font berhak cipta.

## Perintah CLI Utama

Pastikan CLI terpasang (`radian-design --version`, atau `uv tool install radian-design`).

| Perintah | Fungsi |
|---|---|
| `radian-design lint [DESIGN.md]` | Validasi skema `DESIGN.md` dan rasio kontras WCAG secara offline (kode keluar `0` jika 0 error, `1` jika ada error) |
| `radian-design lint [DESIGN.md] --fix` | Auto-fix pasangan warna yang gagal WCAG AA di ruang OKLCH lalu menimpa berkas `DESIGN.md` |
| `radian-design export [DESIGN.md] --target <fmt> --out-dir <dir>` | Ekspor token ke format target: `design-md`, `theme.css`, `tailwind`, `dasa-ui`, atau `tokens.json` |
| `radian-design studio [--port 8420] [--no-browser]` | Jalankan Local Web Studio di `http://127.0.0.1:8420` (Start Hub, OKLCH Ramp, Image-to-`DESIGN.md`, 2-Way Editor, Specimen Canvas 5 studi kasus) |
| `radian-design cache clear` | Bersihkan riwayat proyek lokal dan cache ekstraksi gambar di SQLite lokal |

## Alur Kerja Standar

### 1. Validasi & Perbaiki `DESIGN.md` yang Sudah Ada

```bash
radian-design lint DESIGN.md
# Bila ada error kontras WCAG dan user setuju menimpa file:
radian-design lint DESIGN.md --fix
```

Laporkan jumlah error dan warning apa adanya dari keluaran linter.

### 2. Ekspor Token ke Stack Proyek

Pilih `--target` sesuai stack proyek dan arahkan `--out-dir` ke folder style proyek (jangan menimpa file manual tanpa memberi tahu user):

```bash
# Untuk proyek Django + Dasa UI v3:
radian-design export DESIGN.md --target dasa-ui --out-dir ./static/css

# Untuk proyek Tailwind:
radian-design export DESIGN.md --target tailwind --out-dir ./styles

# Untuk proyek CSS murni atau W3C DTCG:
radian-design export DESIGN.md --target theme.css --out-dir ./styles
radian-design export DESIGN.md --target tokens.json --out-dir ./styles
```

### 3. Perancangan Visual & Stress-Test di Studio Lokal

Jika user ingin merancang dari nol (OKLCH Ramp), mengimpor `theme.css`/`tokens.json`, mengekstrak draf dari screenshot (*Image-to-DESIGN.md*), atau menguji tampilan di **Specimen Canvas** (*Token Sheet*, *SaaS Dashboard*, *Auth & Form*, *Landing Page*, *E-Commerce* dengan mode *Long Overflow*, *Empty State*, *Error State*, Light/Dark, dan viewport `1440px`/`390px`), arahkan user menjalankan:

```bash
radian-design studio
```

### 4. Serah Terima ke `radian-kit`

Setelah `DESIGN.md` lolos `radian-design lint` (0 error) dan token diekspor, arahkan langkah berikutnya ke `kit design sync` (melalui `tool-radian-kit-use`) bila proyek memakai `radian-kit`.

## Checklist

- [ ] `radian-design lint` dijalankan sebelum ekspor token
- [ ] User menyetujui sebelum `lint --fix` menimpa `DESIGN.md`
- [ ] Target ekspor (`dasa-ui`, `theme.css`, `tailwind`, `tokens.json`, `design-md`) dan `--out-dir` sesuai stack proyek
- [ ] Tidak ada API key Vision AI atau rahasia yang tertulis ke repo proyek
- [ ] Hasil error/warning dan daftar berkas hasil ekspor dilaporkan apa adanya

## Keluaran akhir (serah terima)

```yaml
radian_design_result:
  source: "DESIGN.md"
  lint_errors: 0
  lint_warnings: 0
  auto_fixed: true|false
  exported_targets: ["dasa-ui"]
  exported_files: []
  next_step: "kit design sync (opsional)"
```
