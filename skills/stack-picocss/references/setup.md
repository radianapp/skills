# PicoCSS: Setup, Tema, Layout, Tipografi

Diuji: `@picocss/pico` 2.1.1 di Chromium, termasuk CSP `default-src 'self'; script-src 'self'; style-src 'self'`.

## 1. Pasang (Vendor dan Pin)

```bash
npm pack @picocss/pico@2.1.1      # ambil package/css/pico.min.css
# simpan sebagai static/vendor/pico/pico-2.1.1.min.css (commit ke repo)
```

Jika memakai CDN, versi penuh dan SRI wajib. Hash `pico.min.css` 2.1.1 dari paket npm:

```html
<link rel="stylesheet"
      href="https://cdn.jsdelivr.net/npm/@picocss/pico@2.1.1/css/pico.min.css"
      integrity="sha384-L1dWfspMTHU/ApYnFiMz2QID/PlP1xCW9visvBdbEkOLkSSWsP6ZJWhPw6apiXxU"
      crossorigin="anonymous">
```

Verifikasi hash dari file yang benar-benar dilayani CDN sebelum dipakai: `curl -s <url> | openssl dgst -sha384 -binary | openssl base64 -A`. Vendor lebih disarankan karena Pico tidak akan berubah lagi dan CDN tidak lagi dibutuhkan.

Varian yang ada di paket: `pico.min.css` (default), `pico.classless.min.css`, `pico.fluid.classless.min.css`, `pico.conditional.min.css` (dibatasi class `.pico`), dan 20 tema warna (`pico.blue.min.css`, `pico.jade.min.css`, dst). Untuk aplikasi server-rendered pakai `pico.min.css`.

## 2. Urutan Load

```html
{% load static %}
<link rel="stylesheet" href="{% static 'vendor/pico/pico-2.1.1.min.css' %}">
<link rel="stylesheet" href="{% static 'css/brand.css' %}">   {# jembatan --brand-* ke --pico-* #}
<link rel="stylesheet" href="{% static 'css/app.css' %}">
<script src="{% static 'js/theme-init.js' %}"></script>        {# sinkron, di head #}
<script src="{% static 'js/theme.js' %}" defer></script>
```

## 3. CSP

Pico memakai `data:` SVG untuk ikon (checkbox, radio, select, accordion, tombol tutup modal, dll). Diuji: dengan `default-src 'self'` saja, browser memblokir semuanya.

```python
# config/settings/base.py
from django.utils.csp import CSP
SECURE_CSP = {
    "default-src": [CSP.SELF],
    "img-src": [CSP.SELF, "data:"],
    "script-src": [CSP.SELF, CSP.NONCE],
    "style-src": [CSP.SELF, CSP.NONCE],
}
```

Atribut `style="..."` dan `onclick="..."` tidak tercakup nonce dan diblokir (diuji). Gunakan class CSS dan listener di JS statis.

## 4. Dark Mode

Tiga mode lewat `data-theme` di `<html>`: tanpa atribut (ikuti OS), `light`, `dark`.

```javascript
// static/js/theme-init.js — sinkron di <head>, mencegah kedipan
(function () {
  try {
    var saved = localStorage.getItem("theme");
    if (saved === "light" || saved === "dark") document.documentElement.dataset.theme = saved;
  } catch (e) { /* storage diblokir: ikut OS */ }
})();
```

```javascript
// static/js/theme.js
document.addEventListener("click", (e) => {
  const btn = e.target.closest("[data-theme-toggle]");
  if (!btn) return;
  const root = document.documentElement;
  const current = root.dataset.theme ||
    (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  const next = current === "dark" ? "light" : "dark";
  root.dataset.theme = next;
  btn.setAttribute("aria-pressed", String(next === "dark"));
  try { localStorage.setItem("theme", next); } catch (err) {}
});
```

```html
<button type="button" class="outline secondary" data-theme-toggle aria-pressed="false">Tema</button>
```

Diuji di bawah CSP: tema berpindah, `aria-pressed` ikut, dan pilihan bertahan setelah reload.

## 5. Override Warna yang Benar

Pico mendefinisikan variabel **warna** di `:root:not([data-theme=dark]), [data-theme=light]` (spesifisitas lebih tinggi dari `:root`). Diuji: `:root { --pico-primary: red }` **tidak berpengaruh**. Variabel non-warna (radius, spacing, font) ada di `:root` biasa sehingga `:root` cukup.

```css
/* static/css/brand.css — setelah Pico. Tiga blok wajib: light, auto-dark, dark manual. */
:root:not([data-theme=dark]), [data-theme=light] {
  --pico-primary: var(--brand-primary-700);
  --pico-primary-background: var(--brand-primary-700);
  --pico-primary-hover-background: var(--brand-primary-800);
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme]) {
    --pico-primary: var(--brand-primary-300);
    --pico-primary-background: var(--brand-primary-600);
    --pico-primary-hover-background: var(--brand-primary-500);
  }
}
[data-theme=dark] {
  --pico-primary: var(--brand-primary-300);
  --pico-primary-background: var(--brand-primary-600);
  --pico-primary-hover-background: var(--brand-primary-500);
}

/* Variabel non-warna: cukup :root */
:root {
  --pico-border-radius: var(--brand-radius-md);
  --pico-font-family: var(--brand-sans);
}
```

Diuji dengan empat kondisi: light, auto dengan OS gelap, `data-theme=dark`, dan `data-theme=light` di OS gelap. Semuanya memberi warna yang benar.

Variabel primer yang berpengaruh: `--pico-primary` (link, teks), `--pico-primary-background` dan `--pico-primary-hover-background` (tombol). Hanya mengatur `--pico-primary` mengubah link tetapi tombol tetap biru.

## 6. Layout

```html
<header class="container"><nav>...</nav></header>
<main class="container">...</main>
<footer class="container"><small>© 2026 Organisasi</small></footer>
```

- `.container`: lebar maksimum 510, 700, 950, 1200, 1450 px pada breakpoint 576, 768, 1024, 1280, 1536.
- `.container-fluid`: penuh tanpa batas.
- `header`, `main`, `footer` tidak otomatis menjadi container pada build biasa (hanya pada build classless).
- `.grid`: kolom sama lebar; **satu kolom di bawah 768px**.

```html
<div class="grid">
  <div>Kolom 1</div>
  <div>Kolom 2</div>
</div>
```

Atur jarak lewat class di `app.css` (`.grid-roomy { --pico-grid-column-gap: 2rem; }`), bukan `style=` inline.

## 7. Tipografi

Heading memakai ukuran: h1 2rem, h2 1.75rem, h3 1.5rem, h4 1.25rem, h5 1.125rem, h6 1rem. Font dasar fluid: 100% (default), 106.25% (≥576px), 112.5% (≥768px), 118.75% (≥1024px), 125% (≥1280px), 131.25% (≥1536px).

- Satu `<h1>` per halaman; jangan melompat level heading.
- Pakai `<strong>`, `<em>`, `<small>`, `<mark>`, `<del>`, `<ins>`, `<kbd>`, `<code>`, `<blockquote>`, `<abbr>` secara semantik.
