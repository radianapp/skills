---
name: stack-dasa-ui
description: >-
  Panduan design system Dasa UI v3 (open source, MIT; M3 Expressive, warna OKLCH,
  7 palet, kepadatan 8dp, komponen A2UI v2) untuk membangun dan meninjau UI web:
  setup tanpa bundler, tema terang/gelap, palet, density, tombol, kartu, form
  yang tidak melebar dan tidak "telanjang", tabel, modal, toast, aksesibilitas,
  integrasi Django-Cotton/HTMX, migrasi dari v2, dan UI yang dibuat agen AI.
  Pakai saat proyek memakai Dasa UI, user menyebut Dasa UI atau ui.dasa.my.id,
  kelas seperti btn--cta, btn--primary, field__label, modal-backdrop, atau
  meminta membuat halaman, form, dashboard, atau komponen bergaya Dasa. Bukan
  untuk proyek dengan design system lain.
metadata:
  version: "3.0.0"
  status: active
  domain: stack
  type: knowledge
  phase: build
  roles: "developer, designer"
  tags: "dasa-ui, design-system, css, oklch, forms, accessibility, a2ui"
  inputs: "template HTML/Django proyek; kebutuhan layar atau komponen; versi Dasa UI yang dipakai proyek"
  outputs: "markup dan template sesuai kelas, token, dan aturan Dasa UI v3; catatan celah yang ditambal di CSS aplikasi"
  next: "design-wireframe-spec"
  requires: ""
  dependencies: "Folder v3/ Dasa UI (styles.css, dasa-ui.js; opsional a2ui-v2-schema.json) dari github.com/DasaApp/ui atau updater di ui.dasa.my.id; font Plus Jakarta Sans, Inter, JetBrains Mono dimuat oleh halaman"
  limitations: "Hanya Dasa UI v3 (proyek v2 memakai referensi di riwayat git atau migrasi-v2-ke-v3.md); diverifikasi dari kode sumber v3 (styles.css, tokens.css, dasa-ui.js, a2ui-v2-schema.json, style-guide.html) tanpa render browser; halaman ui.dasa.my.id tidak diambil langsung; v3 tidak punya app shell, tabs interaktif, alert, dialog dengan focus trap, atau runtime A2UI, jadi celah itu ditambal di CSS/JS aplikasi"
  example: "Buatkan halaman login dan dashboard dengan Dasa UI v3, form tidak boleh melebar"
  last-reviewed: "2026-12-08"
---

# Dasa UI v3

Dasa UI adalah design system berbasis CSS + sedikit JavaScript, tanpa bundler, lisensi MIT
(repo `github.com/DasaApp/ui`, dokumentasi `ui.dasa.my.id`). **v3** ("Flagship") adalah versi
yang direkomendasikan untuk proyek baru: bentuk M3 Expressive, warna dinamis OKLCH dari satu
seed hue (7 palet), spasi 8dp dengan dua density, gerak spring, dan 4 komponen A2UI v2.
v1 dan v2 tetap ada dan bisa dipakai berdampingan, tetapi v3 **bukan pembaruan kompatibel**
dari v2 (lihat `references/migrasi-v2-ke-v3.md`).

> **Cara memakai**: prinsip dan checklist di file ini selalu berlaku; detail ada di
> `references/` (tabel di bawah). Konvensi proyek (`AGENTS.md`) menang bila berbeda. Cek dulu
> versi yang dipakai proyek (`grep -r "dasa" templates static | head`): jika proyek masih v2,
> jangan mencampur kelas v3. Butuh kelas yang tidak tercantum? Cek `style-guide.html` v3 atau
> `styles.css`; jangan menebak.

## 1. Prinsip Utama

1. **Pakai kelas dan token, bukan gaya sendiri.** Tidak ada warna hex, `oklch()` mentah, ukuran
   piksel untuk spasi, atau `style=""` inline untuk hal yang sudah ada tokennya
   (`--color-*`, `--sp-*`, `--radius-*`). Demo resmi memakai inline style; itu bukan teladan.
2. **Warna brand mengikuti palet.** `data-palette` mengubah hue seed; jangan menulis warna
   brand tetap. Tema gelap (`data-theme="dark"`) memakai token yang sama.
3. **Form tidak melebar penuh dan tidak "telanjang".** Setiap kontrol berada di `.field`
   dengan `label`, dan form dibatasi lebarnya (v3 tidak punya `.form`; buat pembungkus
   di CSS aplikasi, lihat `references/forms.md`).
4. **Tanpa dialog native browser.** Dilarang `alert()`, `confirm()`, `prompt()`, `onclick="return
   confirm(...)"`, dan `hx-confirm`. Pakai modal (`.modal-backdrop`/`.modal-box` atau `<dialog>`)
   dan `DasaUI.toast`.
5. **Aksesibilitas dijaga sendiri.** v3 menyediakan `:focus-visible` dan `prefers-reduced-motion`,
   sisanya tanggung jawab markup: `fieldset` + `legend`, `aria-invalid` + `aria-describedby`,
   `aria-label` untuk tombol ikon, ARIA tab, fokus modal.
6. **Kontras oranye.** `btn--cta` (teks putih di oranye) dan teks oranye kecil: pakai
   `btn--lg` atau teks tebal ≥ 18px, dan `--color-secondary-text` untuk teks oranye di latar
   terang. Kontras palet v3 belum diukur di skill ini; periksa sebelum klaim lolos WCAG.
7. **Perbaikan umum di hulu.** Celah yang dialami semua aplikasi (lihat tabel di bawah) diusulkan
   ke repo design system; aplikasi menambal sementara dengan kelas sendiri bertoken.
8. **Halaman daftar tanpa form inline.** Aksi tambah/ubah dimulai dari tombol atau link
   (`btn--cta`/`btn--primary` di header halaman). Pakai modal hanya untuk form ringkas (≤ 3
   field); lebih dari itu atau ada textarea panjang, buka halaman form tersendiri.
9. **Permukaan statis tetap tenang.** Kartu, tabel, dan form yang hanya menampilkan informasi tidak
   diberi hover mengembang (shadow/scale/border); hover hanya untuk elemen interaktif (tombol,
   tab, link nav, baris yang bisa diklik). Alasannya: hover palsu menyiratkan seluruh blok
   bisa diklik. Bawaan v3 sudah begitu; jangan menambahnya.

## 2. Setup

Salin folder `v3/` ke static proyek (mis. `static/dasa/v3/`) atau jalankan updater resmi
(`update-dasa-ui.ps1` / `.sh`, lihat `ui.dasa.my.id/v3/update.html`; baca skripnya dulu).
Cukup `styles.css` dan `dasa-ui.js`: `styles.css` berisi seluruh token dan komponen.
`css/components.css` hanya mengimpor `tokens.css` + `a2ui.css`, **tanpa** komponen dasar, jangan
dijadikan pengganti `styles.css`.

```html
<!DOCTYPE html>
<html lang="id" data-theme="light" data-palette="dasa" data-density="comfortable">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <!-- Font: styles.css tidak memuatnya. Pakai Google Fonts seperti demo, atau self-host
       (Inter, Plus Jakarta Sans, JetBrains Mono) bila CDN tidak boleh dipakai -->
  <link rel="stylesheet" href="/static/dasa/v3/styles.css">
  <script src="/static/dasa/v3/dasa-ui.js" defer></script>
</head>
```

| Atribut di `<html>` | Nilai | Fungsi |
|---|---|---|
| `data-theme` | `light`, `dark` | Tema; tanpa atribut ikut OS (`prefers-color-scheme`) |
| `data-palette` | `dasa`, `mint`, `sky`, `peach`, `lavender`, `sakura`, `aqua` | Hue seed (warna primer dan aksen) |
| `data-density` | `comfortable`, `compact` | Skala spasi `--sp-*` (compact = 0.78) |

Preferensi pengguna disimpan runtime di `localStorage` (`dasa_ui_v3_prefs`) dan dimuat saat
halaman siap; set atribut dari server bila ingin menghindari kedipan. Tidak ada `data-device`
(profil TV v2).

## 3. Pola Inti

```html
<!-- Form yang benar: kelas v3 + pembungkus lebar milik aplikasi -->
<section class="card">
  <form class="form-narrow" method="post">   <!-- .form-narrow = CSS aplikasi, bertoken -->
    <fieldset class="field-group">
      <legend>Data anggota</legend>
      <div class="field">
        <label class="field__label" for="email">Email</label>
        <input class="input" id="email" name="email" type="email" autocomplete="email">
      </div>
      <div class="field is-invalid">
        <label class="field__label" for="nama">Nama</label>
        <input class="input" id="nama" name="nama" aria-invalid="true" aria-describedby="nama-err">
        <p class="field__error" id="nama-err">Nama wajib diisi.</p>
      </div>
    </fieldset>
    <div class="form-actions">
      <button type="submit" class="btn btn--cta btn--lg">Simpan</button>
      <a class="btn btn--outline" href="..">Batal</a>
    </div>
  </form>
</section>
```

```js
DasaUI.toast("Data tersimpan");          // teks polos, 2800 ms
DasaUI.toast("Tersalin", 5000);          // argumen kedua = durasi (ms), bukan opsi
```

Modal, tabel, tab, dan komponen lain: `references/components.md`.

## Celah v3 dan Jebakan

Diverifikasi dari `styles.css` dan `dasa-ui.js` v3 (bukan dari render browser). Banyak di antaranya
jebakan karena kebiasaan v2.

| Jebakan | Fakta di sumber | Solusi |
|---|---|---|
| `DasaUI.toast(msg, { type: "danger" })` | Argumen kedua adalah durasi (angka). Objek opsi diabaikan dan tidak ada tipe/judul | Toast hanya untuk info singkat; kegagalan penting tampil inline (alert buatan aplikasi bertoken `--color-danger*`) |
| `data-modal-open`, `DasaUI.openModal` | Tidak ada di v3 | Toggle kelas `is-open` pada `.modal-backdrop` dari JS aplikasi, atau `<dialog>` native + `showModal()` |
| Modal tanpa focus trap | `.modal-backdrop` hanya mengatur tampilan | Pindahkan fokus ke dalam modal, Esc menutup, kembalikan fokus ke pemicu |
| `.alert`, `.tabs`, `.app-shell`, sidebar, `.form`, `.field--sm`, `.field__checkbox`, `.empty-state`, pagination | Tidak ada di v3 | Bangun di CSS aplikasi dari token; usulkan ke repo design system |
| `.field__error` tidak tampil | `display: none` sampai `.field.is-invalid` | Tambahkan `is-invalid` di `.field` selain `aria-invalid` di input |
| Textarea/select error tidak merah | `.is-invalid` hanya mewarnai `.input` | Aturan tambahan di CSS aplikasi |
| `.sub-tab` dikira tabs interaktif | Hanya gaya; tanpa JS dan ARIA | Tambahkan `role="tablist/tab"`, `aria-selected`, `aria-controls`, `hidden`, panah keyboard |
| `.dasa-table` terpotong di layar sempit | `.table-wrap` memberi `overflow-x: auto`; tabel tidak | Bungkus `<table class="dasa-table">` dengan `<div class="table-wrap">` |
| Kelas v2 (`btn--brand`, `.stack`, `.cluster`, `.text--h2`, `data-device`) | Tidak ada di v3 | Lihat padanan di `references/migrasi-v2-ke-v3.md` |
| v2 dan v3 dimuat di satu halaman | `.btn`, `.card`, `.field`, `.badge` bentrok | Satu versi per halaman |
| `.switch` tanpa indikator fokus | Input opacity 0, track tanpa gaya fokus | `.switch input:focus-visible + .switch__track { outline … }` di CSS aplikasi |
| Memuat `css/components.css` saja | Hanya impor `tokens.css` + `a2ui.css` | Pakai `styles.css` |
| Font tidak tampil | `styles.css` tidak memuat font | Muat Plus Jakarta Sans, Inter, JetBrains Mono di `<head>` atau self-host |
| Kedipan tema/palet saat halaman dimuat | Runtime memuat `localStorage` setelah DOM siap | Set `data-*` dari server atau skrip kecil di `<head>` |
| `.htmx-indicator` | Tidak ada gayanya | Tambah CSS aplikasi |
| Hover pada `th` dan baris tabel | `th` ber-`cursor: pointer`, baris ber-hover | Hanya biarkan bila memang bisa diurutkan/diklik |

## Panduan Detail

| File | Isi | Baca saat |
|---|---|---|
| `references/components.md` | Kelas semua komponen v3: tombol, split button, kartu, badge, grid, tabel, navigasi, tab, modal, toast, token, ikon | Membuat atau meninjau markup komponen |
| `references/forms.md` | `.field`, error, lebar form (CSS aplikasi), switch, OTP, stepper, Django-Cotton/HTMX | Mengerjakan form |
| `references/api-js-dan-atribut.md` | `DasaUI.*`, atribut `<html>`, penyimpanan preferensi, hal yang tidak ada | Memakai JavaScript Dasa UI |
| `references/a2ui.md` | 4 komponen A2UI v2 (ProgressState, ConfirmationCard, LivingLayout, ResultActionBar), batas v3, keamanan | UI yang disusun agen AI |
| `references/migrasi-v2-ke-v3.md` | Perbedaan setup, atribut, kelas, dan urutan migrasi v2 → v3 | Proyek yang masih v2 atau yang mencampur versi |
| `references/migrasi-dari-rdp-ui.md` | Padanan konsep RDP-UI → Dasa UI v3 | Memindahkan proyek lama dari RDP-UI |

## 4. Standar Desain dan UX

- **Atribut sejajar jangan ditumpuk.** Bila satu blok memuat 3-4 atribut pendek (mis. Tugas,
  Tujuan, Batasan), pakai `.grid-2` di dalam satu `.card` dengan label kecil huruf kapital dan
  teks rata kiri; satu kolom di mobile. Tujuannya terbaca dalam sekali pandang tanpa scroll.
- **Data satu konteks digabung dalam tab.** Beberapa tabel atau log milik entitas yang sama
  digabung dalam satu panel `.sub-tabs` dengan jumlah item di tiap label (`badge`), aksi khusus
  tab di header panel, dan hanya panel aktif yang tampil (lainnya `hidden`).
- **Form sekunder ringkas.** Aksi utilitas di bawah halaman (mis. "Simpan sebagai template")
  disusun satu baris (grid CSS aplikasi) di desktop dan vertikal di mobile.
- **Angka dan kode.** Angka, biaya, urutan, dan tanggal di kolom memakai `font-variant-numeric:
  tabular-nums`; nama event dan versi memakai `.mono`.
- **Satu aksi utama per layar.** Satu `btn--cta` atau `btn--primary` yang dominan.

## 5. Do & Don't

| Lakukan | Jangan |
|---|---|
| `<div class="field">` + `.field__label` + `.input` | `<input>` tanpa pembungkus (gaya bawaan browser) |
| Pembungkus form berlebar terbatas (CSS aplikasi, token) | Form selebar halaman |
| Modal `.modal-backdrop` atau `<dialog>` + `DasaUI.toast` | `alert()`, `confirm()`, `prompt()`, `hx-confirm`, `onclick` |
| `btn--cta`/`btn--primary` untuk satu aksi utama | Banyak tombol berwarna sekaligus |
| `btn--danger` hanya di dialog konfirmasi hapus | `btn--danger` sebagai tombol biasa di daftar |
| Token `var(--color-*)`, `var(--sp-*)` | Hex, `oklch()` mentah, `style=""` |
| SVG inline dengan `aria-hidden` atau `aria-label` | Ikon tanpa teks alternatif di tombol ikon |
| Error tetap tampil sampai diperbaiki (`is-invalid`) | Menyembunyikan error validasi lewat toast otomatis |
| Satu versi Dasa UI per halaman | Mencampur kelas v2 dan v3 |

## 6. Checklist Sebelum Selesai

- [ ] `styles.css` dan `dasa-ui.js` v3 dimuat; font dimuat; `data-theme`, `data-palette`, `data-density` di `<html>`
- [ ] Semua kontrol di dalam `.field` dengan `label for`; tidak ada kelas v2 tersisa
- [ ] Form dibatasi lebarnya; field berkaitan dalam `fieldset` + `legend`
- [ ] Error: `is-invalid`, `aria-invalid="true"`, `aria-describedby`, pesan di `.field__error`
- [ ] Tidak ada `alert()/confirm()/prompt()/hx-confirm/onclick`; `DasaUI.toast` dipanggil dengan (pesan, durasi)
- [ ] Modal: fokus masuk dan kembali, Esc menutup, `role="dialog"` + `aria-modal` + `aria-labelledby`
- [ ] Tab (bila ada) memiliki ARIA dan keyboard; tabel lebar dibungkus `.table-wrap`
- [ ] Komponen yang tidak ada di v3 ditambal di CSS aplikasi dengan token, dan disebut di laporan
- [ ] Tidak ada hex, style inline, atau hover mengembang pada kartu statis; kontras oranye sesuai aturan
- [ ] Laporan menyebut bahwa markup belum dirender di browser bila memang belum
- [ ] Tampilan diperiksa di ≤ 375px, desktop, tema gelap, dan `compact`
