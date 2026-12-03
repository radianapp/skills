# Blades: Setup dan Migrasi dari Pico

Diuji: `@sveti/blades` 3.1.4 di Chromium 158. Isi `@anyblades/blades` 3.1.4 sama (hanya nama paket, URL repo, dan README yang berbeda).

## 1. Pasang (Vendor dan Pin)

```bash
npm pack @sveti/blades@3.1.4          # ambil package/css/blades.min.css
# simpan sebagai static/vendor/blades/blades-3.1.4.min.css (commit ke repo)
```

Jika memakai CDN, versi penuh dan SRI wajib. Hash `css/blades.min.css` 3.1.4 dari paket npm:

```html
<link rel="stylesheet"
      href="https://cdn.jsdelivr.net/npm/@sveti/blades@3.1.4/css/blades.min.css"
      integrity="sha384-arAg3uM2rg81OkQVk83+ZlaSmPQvDeFyawqOyknZ1+qaSTDBCpVipaod++5sWPgs"
      crossorigin="anonymous">
```

README Blades memakai `@3` (rentang mayor) di contoh CDN. Jangan ditiru: untuk proyek muda yang cepat berubah, pin versi penuh. Verifikasi hash dari berkas yang benar-benar dilayani CDN sebelum dipakai: `curl -s <url> | openssl dgst -sha384 -binary | openssl base64 -A`.

## 2. Urutan Load

```html
{% load static %}
<link rel="stylesheet" href="{% static 'vendor/blades/blades-3.1.4.min.css' %}">
<link rel="stylesheet" href="{% static 'css/brand.css' %}">
<link rel="stylesheet" href="{% static 'css/app.css' %}">
<script src="{% static 'js/theme-init.js' %}"></script>   {# sinkron, dari stack-picocss #}
<script src="{% static 'js/theme.js' %}" defer></script>
```

Dengan build layered (`blades.layered.min.css`, seluruhnya di `@layer blades`), CSS tanpa layer menang atas Blades tanpa `!important`. Diuji: `:root { --pico-primary: ... }` dan `button { border-radius: 0 }` di berkas biasa langsung menimpa.

## 3. CSP

Sama dengan Pico: ikon `data:` SVG (checkbox, select, accordion, tombol tutup) memerlukan `img-src 'self' data:`. Diuji: tanpa itu browser memblokir ikon (2 pelanggaran pada halaman uji).

```python
SECURE_CSP = {
    "default-src": [CSP.SELF],
    "img-src": [CSP.SELF, "data:"],
    "script-src": [CSP.SELF, CSP.NONCE],
    "style-src": [CSP.SELF, CSP.NONCE],
}
```

## 4. Tema Gelap

Mekanisme `data-theme` sama dengan Pico. Pakai `theme-init.js` dan `theme.js` dari `stack-picocss` (`references/setup.md` bagian 4). Diuji: `data-theme=dark` dan `data-theme=light` mengalahkan preferensi OS di Blades.

## 5. Override Warna

Blades mendefinisikan warna dengan `light-dark()` (mis. `--pico-primary: light-dark(#0172ad, #01aaff)`), jadi ada tiga cara. Hasil uji di empat kondisi (light, auto dengan OS gelap, `data-theme=dark`, `data-theme=light` di OS gelap):

```css
/* Cara 1 (disarankan): satu blok, sadar tema */
:root {
  --pico-primary: light-dark(var(--brand-primary-700), var(--brand-primary-300));
  --pico-primary-background: light-dark(var(--brand-primary-700), var(--brand-primary-600));
}
```

```css
/* Cara 2: tiga blok gaya Pico, tetap bekerja (kompatibel dengan brand.css lama) */
:root:not([data-theme=dark]), [data-theme=light] { --pico-primary: ...; --pico-primary-background: ...; }
@media (prefers-color-scheme: dark) { :root:not([data-theme]) { --pico-primary: ...; --pico-primary-background: ...; } }
[data-theme=dark] { --pico-primary: ...; --pico-primary-background: ...; }
```

```css
/* Cara 3: satu nilai di :root. Berefek, tetapi SAMA di light dan dark. Hanya untuk warna yang kontras di keduanya. */
:root { --pico-primary: rgb(200, 0, 0); }
```

Cara 1 dan 2 memberi warna yang benar di keempat kondisi. Cara 3 memberi warna sama di semua (kontras bisa buruk di mode gelap). Atur juga `--pico-primary-background` (tombol); `--pico-primary` hanya mengubah link dan teks. `light-dark()` memerlukan browser modern (Baseline sejak 2024).

## 6. Migrasi dari Pico ke Blades

1. Pastikan Pico di proyek sudah di-vendor dan dipin (`stack-picocss`), dan ada uji visual atau checklist a11y per halaman utama sebagai garis dasar.
2. Pilih berkas: **`pico.min.css` dari paket Blades** untuk migrasi paling aman (hanya fork Pico), atau **`blades.min.css`** untuk fitur baru.
3. Ganti link CSS (versi dipin), pertahankan `brand.css` dan `app.css` di belakangnya.
4. Biarkan `brand.css` lama (tiga blok) tetap jalan; sederhanakan ke `light-dark()` belakangan.
5. Periksa halaman: form, modal, dropdown, tabel, dark mode, dan CSP (`img-src data:`).
6. Ganti pola lama yang kini punya padanan tanpa JS (modal `onclick` ke `command`/`commandfor`; dropdown ke popover) per halaman, bukan sekaligus.
7. Catat keputusan di ADR: nama paket (`@sveti` atau `@anyblades`), versi, berkas, dan rencana keluar (`references/status-dan-adopsi.md`).

Perilaku yang tetap sama dengan Pico (diuji): `aria-invalid` hanya berefek di kontrol form dan `<small>` harus tepat setelahnya; `<figure>` tidak men-scroll tabel (pakai `.overflow-auto`); `.container` dan `.grid` berperilaku sama.
