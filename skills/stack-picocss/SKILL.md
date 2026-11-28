---
name: stack-picocss
description: >-
  Panduan PicoCSS v2 sebagai fondasi CSS berbasis semantic HTML: posisi di stack bersama design system, setup, dark mode, layout, tipografi, navigasi, form, komponen native, kustomisasi variabel, aksesibilitas, serta integrasi dengan HTMX dan template Django. Pakai saat menulis atau meninjau HTML/template yang distyling PicoCSS.
metadata:
  version: "2.0.1"
  status: active
  domain: stack
  type: knowledge
  phase: build
  roles: "developer, designer"
  tags: "picocss, css, semantic-html, dark-mode, forms, accessibility"
  inputs: "template HTML"
  outputs: "markup semantik yang memanfaatkan PicoCSS"
  dependencies: "PicoCSS v2"
  limitations: "Tidak menyediakan komponen kompleks; padukan dengan design system proyek"
  example: "Rapikan template form pendaftaran memakai PicoCSS"
  last-reviewed: "2026-11-28"
---
# PicoCSS

---

> **Cara memakai**: prinsip dan checklist di file ini selalu berlaku. Detail per topik ada di `references/` (lihat tabel Panduan Detail); baca hanya bagian yang sedang dikerjakan. Konvensi proyek (`AGENTS.md`, `CLAUDE.md`, ADR) menang jika berbeda dengan skill ini.

## 1. Posisi dalam Stack

```
Lapisan brand / design system proyek (komponen, token, branding)
    ↓ override --pico-* variables
PicoCSS (Foundation — reset, semantic HTML, form, layout)
    ↓ styling otomatis
Semantic HTML (struktur konten)
```

**Tanggung jawab PicoCSS:**
- CSS Reset yang bersih
- Styling otomatis elemen semantic HTML (`header`, `nav`, `main`, `article`, `form`, dll)
- Layout container responsif
- Form elements yang accessible
- Dark/light mode via `data-theme`
- Typography scale responsif
- 130+ CSS variables untuk kustomisasi

**Bukan tanggung jawab PicoCSS:**
- Komponen UI kustom (→ lapisan brand)
- Design tokens warna brand (→ lapisan brand `--brand-*`)
- Interaktivitas (→ HTMX)
- Component composition (→ Django-Cotton)

---

## 2. Prinsip Utama (Selalu Aktif)

1. **HTML semantik dulu** — Tulis elemen yang benar (`<nav>`, `<article>`, `<main>`), PicoCSS akan styling otomatis.
2. **Minimal class** — PicoCSS tidak butuh class untuk elemen standar. Hindari menambah class jika tidak perlu.
3. **CSS Variables untuk kustomisasi** — Jangan override selector Pico langsung. Ganti via `--pico-*` variables.
4. **Lapisan brand menang** — Jika ada konflik antara Pico dan lapisan brand, lapisan brand selalu diutamakan (load setelah Pico).
5. **Jangan lawan defaults** — Jika Pico sudah styling dengan benar, tidak perlu tambah class atau override.
6. **Accessibility bawaan** — PicoCSS sudah handle focus state, contrast, dan ARIA. Jangan di-disable.

---

## Panduan Detail

Isi lengkap dipecah per topik agar hanya bagian yang relevan dibaca. Buka file sesuai kebutuhan:

| File | Bagian | Baca saat |
|---|---|---|
| `references/setup.md` | 3. Setup; 4. Color Scheme (Dark Mode); 5. Layout; 6. Typography | mengerjakan topik tersebut |
| `references/navigation.md` | 7. Navigation; 8. Forms | mengerjakan topik tersebut |
| `references/komponen-native-pico.md` | 9. Komponen Native Pico; 10. CSS Variables — Kustomisasi | mengerjakan topik tersebut |
| `references/aksesibilitas.md` | 11. Aksesibilitas; 12. Integrasi dengan HTMX; 13. Integrasi dengan Django Templates; 15. Tabel Tanggung Jawab Layer | mengerjakan topik tersebut |

## 14. Do & Don't

### ✅ DO

```html
<!-- ✅ Tulis HTML semantik — Pico akan styling otomatis -->
<article>
  <header><h3>Judul</h3></header>
  <p>Konten.</p>
  <footer><button>Aksi</button></footer>
</article>

<!-- ✅ Override via CSS variable, bukan selector override -->
<style>
  :root { --pico-border-radius: 0.75rem; }
</style>

<!-- ✅ Gunakan elemen semantik untuk struktur -->
<header>, <nav>, <main>, <section>, <article>, <aside>, <footer>

<!-- ✅ Form: selalu hubungkan label dengan input -->
<label for="name">Nama</label>
<input id="name" type="text" name="name">

<!-- ✅ Gunakan aria attributes untuk status -->
<input aria-invalid="true">
<button aria-busy="true">
```

### ❌ DON'T

```html
<!-- ❌ Jangan override selector Pico langsung -->
<style>
  button { background: navy !important; }  /* konflik dengan btn */
</style>

<!-- ❌ Jangan pakai div untuk struktur yang ada elemen semantiknya -->
<div class="header">  <!-- ❌ gunakan <header> -->
<div class="nav">     <!-- ❌ gunakan <nav> -->
<div class="main">    <!-- ❌ gunakan <main> -->

<!-- ❌ Jangan skip heading level -->
<h1>Judul</h1>
<h3>Sub-judul</h3>  <!-- ❌ skip h2 -->

<!-- ❌ Jangan lebih dari satu H1 per halaman -->
<h1>Halaman Dashboard</h1>
...
<h1>Statistik</h1>  <!-- ❌ H2 seharusnya -->

<!-- ❌ Jangan remove focus outline -->
<style>
  *:focus { outline: none; }  <!-- ❌ merusak keyboard navigation -->
</style>

<!-- ❌ Jangan hardcode warna -->
<p style="color: #666;">  <!-- ❌ gunakan var(--pico-muted-color) -->

<!-- ❌ Jangan buat komponen dari scratch jika lapisan brand sudah ada -->
<!-- Bukan tanggung jawab Pico untuk ini -->
```

---

## 16. Checklist Sebelum Submit HTML

- [ ] Setiap halaman memiliki **tepat satu** `<h1>`
- [ ] Heading tidak melompat level (H1→H2→H3, bukan H1→H3)
- [ ] Elemen semantic digunakan: `<header>`, `<nav>`, `<main>`, `<footer>`
- [ ] Setiap `<input>` memiliki `<label>` yang terasosiasi
- [ ] Gambar memiliki `alt` attribute (kosong `alt=""` jika dekoratif)
- [ ] Tombol interaktif memiliki teks atau `aria-label`
- [ ] Focus outline tidak di-remove
- [ ] Tidak ada warna hardcoded — gunakan `var(--pico-*)` atau `var(--brand-*)`
- [ ] Tidak ada `!important` kecuali darurat
- [ ] Dark mode tidak pecah (test dengan `data-theme="dark"`)
- [ ] Form group radio/checkbox menggunakan `<fieldset>` + `<legend>`
- [ ] Konten dinamis HTMX memiliki `aria-live`

---

*Skill ini mengacu pada PicoCSS v2.1.1. Selalu load sebelum design system proyek. Untuk design system mandiri seperti Dasa UI v2, ikuti skill `stack-dasa-ui` (umumnya tidak dipadukan dengan PicoCSS). skill `stack-django-cotton` untuk composition, dan skill `stack-htmx` untuk interaktivitas.*
