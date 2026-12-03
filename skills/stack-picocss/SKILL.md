---
name: stack-picocss
description: >-
  Panduan PicoCSS v2.1.1 (versi final, proyek dibekukan) sebagai fondasi CSS semantic HTML untuk proyek Django: setup yang di-vendor dan dipin, urutan load dengan lapisan brand, override variabel warna yang benar untuk light, dark, dan auto, form dan error Django, modal native, tabel, loading state dengan HTMX, aksesibilitas, CSP ketat (img-src data:, tanpa inline style dan handler), serta rencana keluar jika Pico perlu diganti. Pakai saat menulis atau meninjau template yang distyling PicoCSS atau saat memutuskan masa depan Pico di proyek.
metadata:
  version: "3.0.2"
  status: active
  domain: stack
  type: knowledge
  phase: build
  roles: "developer, designer"
  tags: "picocss, css, semantic-html, dark-mode, forms, accessibility, csp, frozen-dependency"
  inputs: "template HTML"
  outputs: "markup semantik yang memanfaatkan PicoCSS dan konfigurasi CSS yang aman"
  requires: ""
  next: "stack-htmx"
  dependencies: "@picocss/pico 2.1.1 (final); diuji di Chromium"
  limitations: "Pico tidak dikembangkan lagi. Tidak ada fitur atau perbaikan baru; tidak menyediakan komponen kompleks (padukan dengan lapisan brand). stack-dasa-ui berdiri sendiri dan tidak memakai Pico."
  example: "Rapikan template form pendaftaran memakai PicoCSS"
  last-reviewed: "2026-12-02"
---

# PicoCSS

> **Cara memakai**: prinsip dan jebakan di file ini selalu berlaku. Detail per topik ada di `references/`. Konvensi proyek (`AGENTS.md`, `CLAUDE.md`, ADR) menang jika berbeda.

Diuji terhadap CSS Pico 2.1.1 dan Chromium (Playwright), termasuk di bawah CSP `default-src 'self'; script-src 'self'; style-src 'self'`.

## 1. Status: Pico Dibekukan

Halaman resmi `picocss.com/docs/maintenance` menyatakan v2.1.1 adalah rilis terakhir, repositori diarsip, dan tidak ada isu, PR, atau rilis baru. Paket npm, CDN jsDelivr, dan situsnya diharapkan tetap online. Lisensi MIT; fork wajib memakai nama sendiri. Halaman itu tidak merekomendasikan pengganti.

Artinya untuk kita:

- Pico aman dipakai sebagai **dependensi beku**: CSS murni, tanpa runtime. Tidak ada yang rusak karena berhenti dirawat.
- Jangan menjanjikan atau menulis fitur "versi terbaru Pico", dan jangan memakai `@latest` atau `@2`. Satu-satunya versi yang valid adalah **2.1.1**.
- Risiko jangka panjang: tidak ada perbaikan bug dan aksesibilitas, dan fitur browser baru tidak akan didukung. Rencana keluar ada di `references/status-dan-rencana-keluar.md`.
- Keputusan mengganti Pico (fork komunitas atau fondasi sendiri) dicatat sebagai ADR, bukan diputuskan per fitur.
- Jalur pengganti yang sudah dievaluasi: skill `stack-blades` (fork drop-in dengan variabel `--pico-*` yang sama).

## 2. Posisi dalam Stack

```
Lapisan brand proyek (komponen, token --brand-*)
    ↓ jembatan ke variabel --pico-*
PicoCSS 2.1.1 (reset, semantic HTML, form, layout)
    ↓
Semantic HTML
```

Pico: reset, styling elemen semantik, form accessible, container dan grid sederhana, dark/light via `data-theme`, ±148 variabel `--pico-*`. Bukan Pico: komponen kustom dan token brand (lapisan brand), interaktivitas (HTMX), komposisi (Django-Cotton).

## 3. Prinsip

1. HTML semantik dulu, minimal class.
2. Kustomisasi lewat variabel `--pico-*`, bukan menimpa selector Pico.
3. Lapisan brand dimuat **setelah** Pico.
4. Jangan melawan default Pico; jangan mematikan focus outline.
5. Tanpa handler dan style inline: proyek dengan CSP (Django 6) memblokirnya.

## 4. Jebakan yang Terbukti di Browser

| Jebakan | Gejala | Solusi |
|---|---|---|
| Override warna di `:root { --pico-primary: ... }` | Tidak berpengaruh: Pico mendefinisikan warna di `:root:not([data-theme=dark]), [data-theme=light]` yang lebih spesifik | Pakai selector yang sama dan tiga blok (light, auto-dark, `[data-theme=dark]`); `references/setup.md` |
| Hanya set `--pico-primary` | Link berubah, tombol tidak | Set juga `--pico-primary-background` dan `--pico-primary-hover-background` |
| `aria-invalid` di `<div>` | Tidak ada styling error | `aria-invalid` hanya berefek di `input`, `select`, `textarea`, `fieldset`, `.grid`; pesan `<small>` harus **tepat setelah** elemen itu |
| Pesan bantuan `<small>` ditaruh sebelum pesan error | Error tampil di bawah teks bantuan, id `aria-describedby` tidak cocok | Urutan: input, `<small id="{{ field.auto_id }}_error">`, lalu `<small id="{{ field.auto_id }}_helptext">`; `aria-describedby` menunjuk kedua id; `references/navigation.md` |
| Radio atau checkbox tanpa `fieldset` dan `legend` | Pembaca layar tidak menyebut pertanyaan grup | `<fieldset><legend>...</legend>` membungkus grup; tiap input tetap punya `<label>` |
| `<figure>` sebagai pembungkus tabel lebar | Tabel tidak bisa di-scroll | `<div class="overflow-auto">` |
| CSP `default-src 'self'` tanpa `img-src data:` | Ikon checkbox, select, accordion, tombol tutup hilang (semuanya `data:` SVG) | `img-src 'self' data:` |
| `onclick=` dan `style="..."` | Diblokir CSP, tombol tidak bereaksi | `data-*` atribut dan JS statis; class CSS |
| `aria-busy="true"` ditulis statis di tombol HTMX | Spinner selamanya | Set lewat event `htmx:beforeRequest`/`afterRequest` di JS statis |
| `.grid` di layar kecil | Satu kolom di bawah 768px | Wajar; jangan mengandalkan grid untuk data tabular |

## 5. Panduan Detail

| File | Isi | Baca saat |
|---|---|---|
| `references/setup.md` | Vendor dan pin, urutan load, CSP, dark mode, jembatan warna brand, layout, tipografi | menyiapkan Pico atau tema |
| `references/navigation.md` | Nav, breadcrumb, form Django dengan error, grup input | membuat form atau navigasi |
| `references/komponen-native-pico.md` | Tombol, card, accordion, modal, dropdown, tabel, progress, tooltip, loading, variabel | memakai komponen native |
| `references/aksesibilitas.md` | Aksesibilitas, HTMX, tabel tanggung jawab layer | meninjau a11y dan integrasi |
| `references/status-dan-rencana-keluar.md` | Status beku, risiko, kriteria memilih fork, jalur migrasi | memutuskan masa depan Pico |

## 6. Checklist

- [ ] Pico di-vendor atau CDN dengan versi penuh `2.1.1` dan SRI
- [ ] Urutan: Pico, lapisan brand, CSS aplikasi
- [ ] Override warna memakai selector tema yang benar dan tiga blok
- [ ] CSP memuat `img-src 'self' data:`
- [ ] Tanpa `onclick`, `oninput`, `style=` inline
- [ ] Tepat satu `<h1>`, heading tidak melompat level
- [ ] Setiap input punya label; radio dan checkbox dalam `fieldset` dengan `legend`
- [ ] Pesan error `<small>` tepat setelah input, **sebelum** pesan bantuan; id `_error` dan `_helptext` cocok dengan `aria-describedby`
- [ ] Laporan akhir menyebut urutan error/help, fieldset+legend, dan apa yang tidak diuji di browser
- [ ] Tabel lebar dalam `overflow-auto`
- [ ] Dark mode diuji (`data-theme=dark`, `data-theme=light`, dan auto)
- [ ] Focus outline tidak dihapus; tidak ada warna hardcoded
- [ ] Konten dinamis HTMX punya `aria-live`
