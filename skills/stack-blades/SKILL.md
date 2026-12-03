---
name: stack-blades
description: >-
  Panduan Blades CSS 3.x (fork dan penerus drop-in PicoCSS, variabel --pico-* sama) untuk proyek Django: memilih berkas CSS (pico, blades, ninja, layered), vendor dan pin versi, migrasi dari Pico, override warna dengan light-dark(), CSP ketat, modal tanpa JS lewat Invoker Commands (command, commandfor, closedby), dropdown popover, float label, kolom, dan risiko adopsi proyek muda. Pakai saat memilih pengganti PicoCSS, saat user menyebut Blades atau blades.dev, saat memigrasikan template Pico, atau saat butuh modal, dropdown, dan label melayang tanpa JavaScript di stack HTMX server-rendered.
metadata:
  version: "1.0.0"
  status: active
  domain: stack
  type: knowledge
  phase: build
  roles: "developer, designer"
  tags: "blades, css, picocss, semantic-html, invoker-commands, popover, dark-mode, csp"
  inputs: "template HTML dan CSS proyek (Pico atau tanpa framework CSS)"
  outputs: "markup semantik dengan Blades, konfigurasi CSS, dan rencana migrasi dari Pico"
  requires: ""
  next: "stack-htmx"
  dependencies: "@sveti/blades 3.1.4 (identik dengan @anyblades/blades 3.1.4); diuji di Chromium 158"
  limitations: "Proyek muda (v2.2 Mei 2026, v3.0 September 2026) dengan nama paket dan organisasi yang sedang berpindah; fitur ninja bersifat eksperimental. Fitur timeline, code-block, icon, dan utilitas ninja belum diuji di skill ini."
  example: "Migrasikan template Pico ke Blades dan ganti modal onclick dengan dialog tanpa JS"
  last-reviewed: "2026-12-02"
---

# Blades CSS

> **Cara memakai**: file ini berisi keputusan dan jebakan yang selalu berlaku. Detail ada di `references/`. Konvensi proyek (`AGENTS.md`, `CLAUDE.md`, ADR) menang jika berbeda. Untuk dasar Pico (semantic HTML, form, layout) baca `stack-picocss`, karena Blades mewarisinya.

Diuji di Chromium 158 (Playwright) dengan `@sveti/blades` 3.1.4, termasuk CSP `default-src 'self'; script-src 'self'; style-src 'self'`.

## 1. Apa Itu Blades dan Kapan Dipakai

Blades adalah fork PicoCSS 2.1.1 (rilis final Pico) ditambah komponen modern, dengan variabel `--pico-*` yang sama. README-nya menyebut cukup ganti `pico.css` dengan `blades.css`. Lisensi MIT.

Pilih Blades jika: proyek sudah memakai Pico dan butuh jalur yang tetap dirawat, atau butuh modal, dropdown, dan label melayang tanpa JavaScript. Tetap di Pico beku jika proyek stabil dan tidak butuh fitur baru. Pertimbangan lengkap dan risiko ada di `references/status-dan-adopsi.md`.

Peringatan nama paket: dua paket npm berisi file identik pada 3.1.4, `@sveti/blades` (dirujuk blades.dev dan repo `open-sveti/blades`) dan `@anyblades/blades` (repo lama). Pilih satu, pin versi penuh, dan catat di ADR.

## 2. Berkas CSS

| Berkas | Isi | Pakai saat |
|---|---|---|
| `css/pico.min.css` | Fork Pico saja (bug fix) | Migrasi paling aman, tanpa fitur baru |
| `css/blades.min.css` | Fork Pico dan komponen Blades (modal modern, popover, float label, kolom, timeline) | **Default** untuk proyek baru |
| `css/blades.ninja.min.css` | Blades plus utilitas dan komponen eksperimental (`.breakout`, `table.responsive`, `--list-marker`) | Hanya jika butuh dan siap mengikuti perubahan |
| `css/layered/blades.layered.min.css` | Seluruhnya di dalam `@layer blades` | Ingin CSS sendiri selalu menang tanpa soal spesifisitas |
| `css/pico.conditional.min.css` | Pico dibatasi `@scope (.pico)` | Pico hanya di sebagian halaman |

## 3. Hasil Uji: Apa yang Sama dan yang Berbeda dari Pico

| Hal | Pico 2.1.1 | Blades 3.1.4 |
|---|---|---|
| Override warna dengan `:root { --pico-primary: ... }` satu nilai | Kalah spesifisitas, tidak berefek | Berefek, tetapi **satu nilai untuk semua mode** (light dan dark sama) |
| Override warna yang sadar tema | Tiga blok selector tema | Tiga blok tetap bekerja; cukup satu blok `light-dark(terang, gelap)` |
| `aria-invalid` hanya di `input`, `select`, `textarea`; `<small>` tepat setelahnya | Ya | Sama (tidak berubah) |
| `<figure>` men-scroll tabel | Tidak, pakai `.overflow-auto` | Sama |
| Ikon `data:` SVG, CSP butuh `img-src 'self' data:` | Ya | Sama |
| `<dialog>` tertutup tersembunyi, `showModal()` dan Esc | Ya | Ya |
| Buka dan tutup dialog tanpa JS (`command`, `commandfor`) | Tidak ada | Ada; jalan di bawah CSP ketat, juga pada konten yang dimuat dinamis |
| `closedby="any"` menutup dialog saat klik di luar | Tidak ada | Ada |
| Dropdown `<ul popover>` | Hanya `details.dropdown` | Ada, plus `details.dropdown` tetap |
| Float label | Tidak ada | Ada (`label > span` dan input dengan `placeholder=" "`) |
| Build ber-layer (`@layer blades`) | Tidak ada | Ada; CSS tanpa layer menang tanpa `!important` |

## 4. Jebakan

| Jebakan | Gejala | Solusi |
|---|---|---|
| Satu nilai `--pico-primary` di `:root` | Warna sama di mode gelap, kontras buruk | `light-dark(terang, gelap)` atau tiga blok tema |
| `command="show-modal"` di browser lama | Tombol tidak melakukan apa-apa | Invoker Commands butuh Chrome/Edge 135, Firefox 144, Safari 26.2; sediakan listener `showModal()` sebagai fallback jika perlu browser lebih lama |
| Float label tanpa `placeholder=" "` | Label selalu kecil di atas input dan tidak pernah tampil besar saat input kosong | Beri `placeholder=" "` (satu spasi) pada input |
| `@latest`, `@3`, atau `@^3` di CDN | Versi bergeser tanpa disadari pada proyek muda | Pin versi penuh dengan SRI atau vendor |
| Memakai ninja tanpa pin | Utilitas eksperimental bisa berubah | Pakai hanya jika sudah dipin dan diuji visual |
| `onclick`, `style=` | Diblokir CSP | Invoker Commands, class CSS, JS statis |
| Menimpa selector Blades dengan `!important` | Sulit dirawat | Build layered atau variabel `--pico-*` |

## 5. Panduan Detail

| File | Isi | Baca saat |
|---|---|---|
| `references/setup-dan-migrasi.md` | Instalasi, pin, SRI, urutan load, CSP, tema, override warna, migrasi Pico ke Blades | menyiapkan atau memigrasikan |
| `references/komponen-modern.md` | Modal, dropdown popover, float label, kolom, tabel, integrasi HTMX | memakai komponen Blades |
| `references/status-dan-adopsi.md` | Fakta proyek, risiko, kriteria adopsi, rencana keluar | memutuskan memakai Blades |

## 6. Checklist

- [ ] Satu nama paket dipilih dan versi penuh dipin (3.1.4), vendor atau SRI
- [ ] Berkas CSS dipilih sesuai tabel (default `blades.min.css`)
- [ ] Urutan load: Blades, brand, CSS aplikasi
- [ ] Warna memakai `light-dark()` atau tiga blok tema, dites di light, auto-dark, dan `data-theme=dark`
- [ ] CSP memuat `img-src 'self' data:`
- [ ] Tanpa `onclick` dan `style=`; dialog memakai `command` dan `commandfor`
- [ ] Browser target mendukung Invoker Commands atau ada fallback JS
- [ ] Komponen ninja hanya dipakai jika perlu, dengan catatan eksperimental
- [ ] Aturan Pico tetap berlaku: satu `h1`, label terasosiasi, `aria-invalid` di input
- [ ] Ada uji visual atau checklist a11y per halaman utama setelah migrasi
