---
name: stack-htmx
description: >-
  Panduan HTMX 2 dengan Django 6: setup yang aman (self-host, htmx-config, CSRF lewat hx-headers, CSP tanpa unsafe-eval), response 422 yang benar-benar tampil, template partial (partialdef) sebagai fragment, CRUD, live search, infinite scroll, modal, validasi real-time, redirect saat sesi habis, toast lewat HX-Trigger, out-of-band swap, polling, dan keamanan konten user (hx-disable). Pakai saat menambahkan interaktivitas tanpa SPA, partial update, atau meninjau kode dengan atribut hx-*. Bukan untuk aplikasi SPA berbasis JSON.
metadata:
  version: "3.0.0"
  status: active
  domain: stack
  type: knowledge
  phase: build
  roles: "developer"
  tags: "htmx, hypermedia, partial-update, django, csp, interactivity"
  inputs: "view dan template Django"
  outputs: "view yang mengembalikan fragment HTML dan template hx-*"
  requires: ""
  next: "stack-pytest-django"
  dependencies: "htmx.org 2.0.x (diuji 2.0.11), django-htmx 1.29, Django 6.x"
  limitations: "Bukan untuk SPA berbasis JSON. Target HTMX 2.x; HTMX 4 masih tag npm 'next' dan belum dicakup."
  example: "Buat live search daftar karyawan dengan HTMX"
  last-reviewed: "2026-12-02"
---

# HTMX

> **Cara memakai**: prinsip dan jebakan di file ini selalu berlaku. Detail per topik ada di `references/`. Konvensi proyek (`AGENTS.md`, `CLAUDE.md`, ADR) menang jika berbeda.

Semua jebakan di bawah diuji di browser sungguhan (Chromium + HTMX 2.0.11 + Django 6.1.3 + django-htmx 1.29), termasuk di bawah CSP `script-src 'self'` tanpa `unsafe-eval`.

## 1. Prinsip

1. **Server merender HTML**, bukan JSON. Setiap fitur dimulai dari "fragment apa yang dikembalikan server?".
2. **URL dan method HTTP adalah kontrak**. Halaman tetap berfungsi tanpa JS (progressive enhancement).
3. **Fragment = `{% partialdef %}`** (Django 6), dirender dengan `render(request, "items/list.html#row", ctx)`. Satu file template, tanpa file `_fragment.html` terpisah. File `_nama.html` boleh untuk fragment yang dipakai banyak halaman.
4. **JS seminimal mungkin**, dan tanpa handler inline: `hx-on:*`, `onclick=`, dan `<script>` inline tanpa nonce gagal di bawah CSP ketat.
5. **Izin dan kepemilikan data dicek di server** pada setiap endpoint fragment. Endpoint HTMX adalah endpoint publik biasa.

## 2. Jebakan HTMX 2 yang Wajib Diketahui

| Jebakan | Gejala | Solusi |
|---|---|---|
| Respons 4xx/5xx **tidak di-swap** secara default, termasuk **422** | Form invalid tidak menampilkan error sama sekali | Atur `responseHandling` di `<meta name="htmx-config">` (`references/setup.md`) |
| `hx-patch`/`hx-put` mengirim body form-encoded, tetapi Django hanya mengisi `request.POST` untuk POST | `request.POST` kosong di view PATCH | Pakai `hx-post` ke endpoint update, atau `QueryDict(request.body)` |
| `@login_required` mengalihkan (302) dan HTMX mengikutinya | Halaman login muncul di dalam elemen target | Dekorator `htmx_login_required` yang membalas `HX-Redirect` (`references/keamanan-auth-csp.md`) |
| Sentinel infinite scroll yang tidak diganti | Hanya halaman 2 yang termuat | Sentinel memakai `hx-swap="outerHTML"` dan fragment membawa sentinel berikutnya |
| `hx-on:*`, filter `hx-trigger` dan `hx-vals="js:..."` memakai eval | Mati diam-diam di bawah CSP tanpa `unsafe-eval` | Daftarkan listener di file JS statis; set `allowEval: false` |
| Style indikator HTMX disisipkan inline | Pelanggaran CSP `style-src` | `includeIndicatorStyles: false` dan tulis CSS `.htmx-indicator` sendiri |
| `HX-Trigger` dengan JSON: `event.detail` memuat `elt` (elemen DOM) | `JSON.stringify(e.detail)` melempar error sirkular | Destrukturisasi: `const { message, type } = e.detail` |
| Respons 403 CSRF tidak di-swap | Tombol "tidak bereaksi" | Listener `htmx:responseError` yang menampilkan pesan |

## 3. Alur Kerja

1. Setup sekali per proyek: `references/setup.md` (base template, `htmx-config`, `htmx-init.js`).
2. Pilih pola: CRUD dan live search (`references/setup.md`), infinite scroll, modal, OOB, header, event (`references/pattern-infinite-scroll.md`), toast dan anti-pattern (`references/pola-notifikasi-toast.md`).
3. Keamanan, sesi habis, CSP, dan test: `references/keamanan-auth-csp.md`.
4. Tulis test per endpoint (sukses, tanpa login, data milik user lain, input salah dengan 422, partial vs halaman penuh) memakai `stack-pytest-django`.

## Panduan Detail

| File | Isi | Baca saat |
|---|---|---|
| `references/setup.md` | Instalasi, `htmx-config`, base template, `htmx-init.js`, atribut inti, swap, trigger, CRUD, live search | menyiapkan HTMX atau membuat CRUD |
| `references/pattern-infinite-scroll.md` | Infinite scroll, modal `<dialog>`, validasi real-time, response header, loading state, CSRF, event | mengerjakan topik tersebut |
| `references/pola-notifikasi-toast.md` | Toast via `HX-Trigger`, OOB swap, polling, anti-pattern | mengerjakan topik tersebut |
| `references/keamanan-auth-csp.md` | Redirect saat sesi habis, CSP, `hx-disable` untuk konten user, cache dan `Vary`, test | meninjau keamanan atau menulis test |

## 4. Checklist Sebelum Deploy

- [ ] HTMX di-self-host (atau CDN dengan versi dipin dan SRI), bukan `@2` tanpa versi
- [ ] `<meta name="htmx-config">` berisi `responseHandling` (422 tampil), `allowEval: false`, `includeIndicatorStyles: false`, `historyCacheSize: 0` jika halaman memuat data sensitif
- [ ] CSRF dikirim lewat `hx-headers` di `<body>` dan `htmx:responseError` ditangani
- [ ] Middleware `django_htmx.middleware.HtmxMiddleware` aktif
- [ ] Form invalid dibalas **422** dengan fragment form berisi error
- [ ] Endpoint update memakai POST (atau PATCH dengan `QueryDict(request.body)`)
- [ ] Endpoint yang butuh login memakai `htmx_login_required`
- [ ] Setiap query di view fragment difilter dengan pemilik atau tenant
- [ ] Tidak ada `hx-on:*`, `onclick=`, atau `<script>` tanpa nonce jika CSP aktif
- [ ] Konten buatan user dibungkus `hx-disable`
- [ ] View yang URL-nya melayani halaman penuh dan fragment memakai `Vary: HX-Request`
- [ ] Indikator loading dan `hx-disabled-elt` ada di aksi yang butuh waktu
- [ ] Polling tidak lebih cepat dari 10 detik, dan berhenti saat selesai (HTTP 286)
- [ ] Test ada per endpoint: sukses, tanpa login, milik user lain, 422
