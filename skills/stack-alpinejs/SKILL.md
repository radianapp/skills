---
name: stack-alpinejs
description: >-
  Konvensi Alpine.js 3 untuk interaktivitas sisi klien yang ringan di template
  server-side (Django, Laravel, Rails) yang memakai CSP ketat: state lokal UI
  (dropdown, tab, accordion, toggle, counter) dengan build @alpinejs/csp,
  komponen terdaftar lewat Alpine.data di file JS statis, x-cloak, ARIA yang
  di-bind ke state, dan kombinasi dengan HTMX (termasuk jebakan detail.successful
  pada respons 422). Pakai saat membuat interaksi UI kecil di halaman
  server-rendered atau saat user menyebut Alpine.js, x-data, x-show, atau x-cloak.
  Data dan submit form ke server tetap lewat HTMX/form biasa; modal dan toast
  mengikuti design system proyek (mis. stack-dasa-ui).
metadata:
  version: "2.0.0"
  status: active
  domain: stack
  type: knowledge
  phase: build
  roles: "developer, designer"
  tags: "alpinejs, frontend, interactivity, htmx, csp, server-rendered"
  inputs: "template HTML"
  outputs: "komponen Alpine.js sesuai konvensi dan kompatibel CSP"
  requires: ""
  next: "stack-htmx"
  dependencies: "Alpine.js 3.x (@alpinejs/csp)"
  limitations: "Bukan untuk state aplikasi kompleks atau SPA; x-for, x-teleport, dan plugin Alpine belum diuji di build CSP"
  example: "Buat tab dan dropdown aksi di halaman profil dengan CSP ketat"
  last-reviewed: "2026-12-03"
---

# Alpine.js

## Kapan Dipakai

State lokal UI murni: buka/tutup, tab, accordion, toggle, hitung karakter. **Data dari/ke
server** (simpan, muat ulang daftar) memakai HTMX atau form biasa (`stack-htmx`). Bila
elemen native sudah cukup (`<details>`, `<dialog>`, `popover`), pakai itu dan jangan
menambah Alpine.

## Keputusan Utama: build CSP

Proyek Django 6 dengan `SECURE_CSP` tanpa `'unsafe-eval'` **harus** memakai
`@alpinejs/csp`. Build standar mengevaluasi atribut dengan `new Function` dan diblokir
(terbukti: semua `x-show`/`@click` mati, error `unsafe-eval` di konsol). Konsekuensinya,
atribut hanya boleh berisi ekspresi sederhana dan logika dipindah ke `Alpine.data`.

## Aturan

1. **Build:** `@alpinejs/csp` 3.17.6, di-vendor dan dipin (lihat `references/setup.md`).
   Jangan menambah `'unsafe-eval'` ke CSP demi Alpine.
2. **Komponen terdaftar:** `x-data="nama"` (tanpa kurung dan tanpa objek inline) dan
   definisinya di file JS statis lewat `Alpine.data("nama", () => ({ ... }))`.
3. **Urutan script:** file pendaftaran dimuat **sebelum** `alpine-csp.js` (dua-duanya
   `defer`). Bila sesudahnya, `x-data` gagal dengan "Undefined variable".
4. **Atribut sederhana saja.** Boleh: akses properti, pemanggilan method, `!x`, ternary,
   `a + b`, `n++`, assignment. Dilarang di build CSP: `if`, arrow function, template
   literal. Pindahkan ke method komponen.
5. **Tanpa `<script>` inline.** Fungsi komponen tidak ditulis di template; CSP memblokirnya
   kecuali ber-nonce.
6. **`x-cloak`** bersama `x-show` untuk yang awalnya tersembunyi, dengan CSS
   `[x-cloak]{display:none !important}`.
7. **Aksesibilitas:** ARIA di-bind ke state (`:aria-expanded`, `:aria-selected`) dan
   hanya dipakai bersama role yang sah (`aria-selected` butuh `role="tab"`).
   Elemen interaktif tetap `<button>`/`<a>`; tutup dengan Esc dan klik di luar.
8. **Progressive enhancement:** alur penting tetap bisa dipakai tanpa JS.
9. **Design system menang:** dialog/toast/dropdown yang sudah ada di design system
   proyek (mis. Dasa UI) dipakai, bukan dibuat ulang dengan Alpine.
10. **HTMX:** jangan memanggil API dengan `fetch` di Alpine. Untuk menutup form setelah
    sukses, periksa `e.detail.xhr.status`, **bukan** `e.detail.successful`
    (lihat `references/alpine-htmx.md`).

## Jebakan

| Gejala | Penyebab | Perbaikan |
|---|---|---|
| Semua `x-show`/`@click` mati, error `unsafe-eval` di konsol | Build standar di bawah CSP | Ganti ke `@alpinejs/csp` |
| `CSP Parser Error: Unexpected token` | `if`, arrow, atau template literal di atribut | Pindah ke method di `Alpine.data` |
| `Undefined variable: tabs` | File `Alpine.data` dimuat setelah Alpine | Muat sebelum `alpine-csp.js` |
| Form tertutup padahal validasi 422 gagal | `detail.successful` bernilai true pada 422 bila `responseHandling` menandai 422 `error:false` | Periksa `e.detail.xhr.status < 300` |
| Elemen tersembunyi berkedip saat load | `x-cloak` tanpa CSS-nya | Tambah `[x-cloak]{display:none !important}` |
| `aria-selected` tidak dibaca pembaca layar | Dipasang pada `<button>` tanpa `role="tab"` | Tambah `role="tablist"`/`role="tab"`/`role="tabpanel"` |

## Checklist

- [ ] `@alpinejs/csp` di-vendor, versi dipin, SRI bila dari CDN
- [ ] CSP tanpa `'unsafe-eval'`, tidak ada `<script>` inline
- [ ] Semua komponen lewat `Alpine.data`, file dimuat sebelum Alpine
- [ ] Tidak ada `if`/arrow/template literal di atribut
- [ ] `x-cloak` plus CSS-nya
- [ ] ARIA di-bind ke state dan role sah; Esc dan klik-di-luar menutup
- [ ] Penutupan form setelah HTMX memakai `xhr.status`
- [ ] Laporan menyebut apa yang belum diuji di browser

## Referensi

- `references/setup.md`: vendor/pin, base.html, file pendaftaran, CSP.
- `references/komponen.md`: tab, dropdown, accordion, counter, fokus.
- `references/alpine-htmx.md`: menutup form, 422, fragmen hasil swap, event.
