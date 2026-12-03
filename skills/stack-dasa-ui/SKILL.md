---
name: stack-dasa-ui
description: >-
  Panduan design system Dasa UI v2 (open source, MIT) untuk membangun dan
  meninjau UI web: setup tanpa bundler, tema terang/gelap, palet, profil
  perangkat, app shell dengan sidebar, form yang tidak melebar dan tidak
  "telanjang", tombol, alert, toast, dialog, tabel, empty state, ikon, aturan
  aksesibilitas, integrasi Django-Cotton/HTMX, dan protokol A2UI untuk UI yang
  dibuat agen AI. Pakai saat proyek memakai Dasa UI, user menyebut Dasa UI,
  ui.dasa.my.id, kelas seperti btn--cta, field, app-shell, atau meminta membuat
  halaman, form, dashboard, atau komponen dengan gaya Dasa. Bukan untuk proyek
  dengan design system lain.
metadata:
  version: "2.0.0"
  status: active
  domain: stack
  type: knowledge
  phase: build
  roles: "developer, designer"
  tags: "dasa-ui, design-system, css, forms, app-shell, accessibility, a2ui"
  inputs: "template HTML/Django proyek; kebutuhan layar atau komponen"
  outputs: "markup dan template sesuai kelas, token, dan aturan Dasa UI v2"
  next: "design-wireframe-spec"
  requires: ""
  dependencies: "Folder v2/ Dasa UI (styles.css, dasa-ui.js, icons.svg) dari github.com/DasaApp/ui; opsional runtime A2UI"
  limitations: "Hanya Dasa UI v2 (v1 untuk proyek lama); diverifikasi dari kode sumber (tokens.css, components.css, dasa-ui.js, a2ui/*) tetapi belum dirender di browser; atribut yang tidak terdokumentasi dicek di sumber, bukan ditebak"
  example: "Buatkan halaman login dan dashboard dengan Dasa UI v2, form tidak boleh melebar"
  last-reviewed: "2026-12-03"
---

# Dasa UI v2

Dasa UI adalah design system berbasis CSS + sedikit JavaScript, tanpa bundler, lisensi
MIT (repo `github.com/DasaApp/ui`, dokumentasi `ui.dasa.my.id`). **v2** responsif penuh
(mobile, tablet, desktop, TV) dan direkomendasikan; **v1** ukuran tetap, hanya untuk proyek
lama. Keduanya bisa berdampingan.

> **Cara memakai**: prinsip dan checklist di file ini selalu berlaku. Detail ada di
> `references/` (tabel di bawah). Konvensi proyek (`AGENTS.md`) menang bila berbeda.
> Jika butuh kelas atau atribut yang tidak tercantum di sini maupun di references, cek
> style guide (`ui.dasa.my.id/v2/style-guide.html`) atau `dasa-ui.js`; jangan menebak.

## 1. Prinsip Utama

1. **Pakai kelas dan token, bukan gaya sendiri.** Tidak ada warna hex, ukuran, atau
   `style=""` inline untuk hal yang sudah disediakan Dasa UI. Warna dari token
   (`--color-bg`, `--color-surface`, `--color-border`, warna brand).
2. **Warna brand tetap di semua tema**; yang berubah hanya latar, permukaan, border, dan teks.
3. **Form tidak melebar penuh dan tidak "telanjang".** Setiap input berada di dalam `.field`
   (atau komponen form proyek yang menghasilkan `.field`), dan form dibatasi `.form` atau
   `.card--form`.
4. **Tanpa dialog native browser.** Dilarang `alert()`, `confirm()`, `prompt()`, termasuk
   `onclick="return confirm(...)"` dan `hx-confirm`. Pakai `<dialog>` dan `DasaUI.toast`.
5. **Aksesibilitas bawaan dijaga.** `fieldset` + `legend` untuk kelompok field,
   `aria-invalid` pada input yang salah, label untuk tombol ikon, fokus `:focus-visible`,
   hormati `prefers-reduced-motion`.
6. **Kontras oranye.** Teks oranye kecil di latar terang memakai
   `--color-brand-secondary-text` (#C24100); tombol oranye dengan teks putih tebal pakai
   `btn--lg` atau teks ≥ 18px.
7. **Perbaikan umum di hulu.** Aturan yang berlaku untuk semua aplikasi ditambahkan di repo
   design system, lalu aplikasi menyalin versi baru; jangan menambal CSS aplikasi untuk
   masalah yang umum.
8. **Halaman daftar tanpa form inline.** Aksi tambah/ubah selalu dimulai dari tombol atau
   link (`.btn--cta` di header halaman atau tombol di kanan atas tabel). Pakai
   `<dialog class="modal">` hanya untuk form ringkas (≤ 3 field); jika field banyak
   (> 3 field atau ada textarea panjang), buka di halaman form tersendiri.

## 2. Setup

Salin folder `v2/` ke static proyek (mis. `static/dasa/v2/`), lalu:

```html
<html lang="id" data-theme="light">
<head>
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <link rel="stylesheet" href="/static/dasa/v2/styles.css">
  <script src="/static/dasa/v2/dasa-ui.js" defer></script>
</head>
```

| Atribut di `<html>` | Nilai | Fungsi |
|---|---|---|
| `data-theme` | `light`, `dark` | Tema |
| `data-palette` | `mint`, `sky`, `peach`, `lavender`, `sakura`, `butter`, `aqua`, `lilac` (kosong = palet Dasa) | Palet warna (kontras diuji ≥ 5:1) |
| `data-device` | `compact`, `regular`, `large`, `tv` | Skala teks, kepadatan, overscan dan fokus D-pad untuk TV (juga bisa di `.surface`) |

`dasa-ui.js` dibutuhkan untuk alert yang bisa ditutup/otomatis tertutup, toast, dropdown,
focus trap dialog, tabs, dan penggantian palet.

`styles.css` hanya berisi tiga `@import` (`tokens.css`, `components.css`, `palettes.css`);
salin ketiganya bersama `styles.css`. Tanpa `data-theme`, tema mengikuti `prefers-color-scheme`
OS (gelap bila OS gelap); `data-theme="light"` mengunci tema terang, `"dark"` mengunci gelap.
Palet dan `data-device` terverifikasi (8 palet; `compact`, `regular`, `large`, `tv`).

## 3. Pola Inti

```html
<!-- Form yang benar -->
<section class="card card--form">
  <form class="form" method="post">
    <fieldset class="fieldset fieldset--plain">
      <legend>Data anggota</legend>
      <div class="form-row">
        <div class="field"><label for="email">Email</label><input id="email" name="email" type="email"></div>
        <div class="field field--error">
          <label for="nama">Nama</label>
          <input id="nama" name="nama" type="text" aria-invalid="true" aria-describedby="nama-err">
          <p class="field__error" id="nama-err">Nama wajib diisi.</p>
        </div>
      </div>
      <div class="field field--sm"><label for="batas">Batas</label><input id="batas" name="batas" type="number"></div>
      <label class="field__checkbox"><input type="checkbox" name="aktif"> <span>Aktif</span></label>
    </fieldset>
    <div class="form__actions">
      <button type="submit" class="btn btn--cta">Simpan</button>
      <a class="btn btn--outline" href="..">Batal</a>
    </div>
  </form>
</section>
```

```js
// Notifikasi
DasaUI.toast("Data tersimpan", { type: "success", title: "Berhasil", duration: 5000 });
DasaUI.toast("Gagal menyimpan", { type: "danger", title: "Gagal", duration: 0 });  // 0 = tidak tertutup otomatis
```

## Jebakan yang Terbukti di Sumber

Diverifikasi dari `components.css`, `tokens.css`, dan `dasa-ui.js` v2 (bukan dari render browser).

| Jebakan | Fakta di sumber | Solusi |
|---|---|---|
| `DasaUI.toast(..., { type: "error" })` | Kelas dibentuk `alert--<type>`; yang ada hanya `success`, `info`, `warning`, `danger`. `alert--error` tidak punya gaya | Pakai `type: "danger"` (alert dan toast) |
| `btn--danger` | Tidak ada varian tombol merah | `btn--outline` dengan teks jelas, atau tambah `.btn--danger` di CSS aplikasi dengan `var(--color-danger)` dan usulkan ke repo design system |
| `badge--success` / `badge--danger` | Hanya `badge--primary` dan `badge--secondary` | Pakai badge yang ada, atau CSS aplikasi dengan token `--color-success` / `--color-danger` |
| `onclick="...showModal()"` | Dialog dibuka dengan atribut | `data-modal-open="id-dialog"` pada pemicu, `data-modal-close` di tombol tutup, atau `DasaUI.openModal(id)` dari JS statis |
| Markup tabs tebakan | Tabs memakai `.tabs[role="tablist"]`, `.tabs__link[role="tab"]`, panel lewat `aria-controls`; panel nonaktif diberi `hidden` | Lihat `references/components.md` bagian 6 |
| Tabel lebar terpotong | `.table-wrap` memberi `overflow-x: auto`; `.table` tidak | Bungkus `<table class="table">` dengan `<div class="table-wrap">` |
| `.form--narrow` dipakai tanpa `.form` | Hanya mengatur `--form-width` | Selalu `class="form form--narrow"` |
| `.htmx-indicator` | Tidak ada aturannya di `components.css` | Tambah CSS aplikasi (apalagi bila htmx `includeIndicatorStyles:false`) |
| Font display dikira Montserrat | `--font-display` dan `--font-body` = DM Sans; `--font-copy` = Roboto | Pakai token, jangan menulis nama font |
| `data-theme` dihilangkan | Tema ikut OS (media query) | Set `data-theme` sesuai kebutuhan |

## Panduan Detail

| File | Isi | Baca saat |
|---|---|---|
| `references/components.md` | Kelas semua komponen: tombol, kartu, badge, alert, toast, dialog, tabs, accordion, dropdown, switch, tabel, pagination, empty state, skeleton, ikon, layout utilitas, app shell | Membuat atau meninjau markup komponen |
| `references/api-js-dan-atribut.md` | `DasaUI.*`, atribut `data-*`, event, perilaku dialog, alert, tabs, dropdown | Memakai JavaScript atau atribut Dasa UI |
| `references/forms.md` | Form lengkap: lebar field, error, hint, checkbox, input mandiri (search/chat), komponen Django-Cotton, kepadatan aplikasi | Mengerjakan form |
| `references/a2ui.md` | Protokol A2UI v1.0: agen mengirim JSON terdaftar, runtime merender dengan Dasa UI | UI yang disusun agen AI |
| `references/migrasi-dari-rdp-ui.md` | Padanan konsep RDP-UI → Dasa UI v2 | Memindahkan proyek lama dari RDP-UI |

## 4. Do & Don't

| Lakukan | Jangan |
|---|---|
| `<div class="field">` di setiap input | `<input>` tanpa pembungkus (tampil polos bawaan browser) |
| `.form` / `.card--form`, `.field--sm` untuk input pendek | Form selebar halaman |
| `<dialog class="modal">` + `data-modal-open`/`data-modal-close` + `DasaUI.toast` | `alert()`, `confirm()`, `prompt()`, `hx-confirm`, `onclick` |
| `btn--cta` untuk satu aksi utama per layar | Banyak tombol oranye sekaligus |
| Tombol/link ke `<dialog>` (≤ 3 field) atau halaman baru (> 3 field) | Menaruh inline form di halaman daftar atau form panjang di dalam modal |
| Token `var(--color-*)` | Warna hex atau `style=""` |
| Ikon dari sprite `icons.svg` dengan `aria-hidden` atau label | Ikon tanpa teks alternatif di tombol ikon |
| Error tetap tampil sampai diperbaiki | `data-autoclose` pada alert error |

## 5. Checklist Sebelum Selesai

- [ ] `styles.css` dan `dasa-ui.js` v2 dimuat; `data-theme` di `<html>`
- [ ] Semua input di dalam `.field`; checkbox/radio memakai `.field__checkbox`
- [ ] Form dibatasi lebarnya; field berkaitan dalam `fieldset` + `legend`
- [ ] Error: `.field--error`, `aria-invalid="true"`, pesan di `.field__error`
- [ ] Tidak ada `alert()/confirm()/prompt()/hx-confirm/onclick`; toast/alert error bertipe `danger`
- [ ] Tidak memakai kelas yang tidak ada (`btn--danger`, `badge--success`, `alert--error`) tanpa CSS aplikasi
- [ ] Laporan menyebut bahwa markup belum dirender di browser bila memang belum
- [ ] Tidak ada warna hex atau style inline; kontras oranye sesuai aturan
- [ ] Tampilan diperiksa di layar kecil (≤ 375px), desktop, dan tema gelap
