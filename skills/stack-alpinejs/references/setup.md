# Setup Alpine.js (build CSP)

## Vendor dan pin

```bash
npm pack @alpinejs/csp@3.17.6   # ambil dist/cdn.min.js dari tarball
cp package/dist/cdn.min.js static/vendor/alpine/alpine-csp-3.17.6.min.js
```

Simpan nama berversi supaya cache dan audit jelas. Bila memakai CDN, pin versi dan
tambahkan `integrity` (hitung sendiri; hash CDN belum dicocokkan di sini):

```html
<script defer src="https://cdn.jsdelivr.net/npm/@alpinejs/csp@3.17.6/dist/cdn.min.js"
        integrity="sha384-..." crossorigin="anonymous"></script>
```

CDN butuh `script-src` yang mengizinkan hostnya; vendor lokal cukup `'self'`.

## base.html

```html
{% load static %}
<link rel="stylesheet" href="{% static 'css/app.css' %}">
<script defer src="{% static 'js/alpine-components.js' %}"></script>
<script defer src="{% static 'vendor/alpine/alpine-csp-3.17.6.min.js' %}"></script>
```

Urutan itu wajib: pendaftaran dulu, Alpine sesudahnya. Tes: dibalik, `x-data="tabs"`
menghasilkan `Undefined variable: tabs`.

Taruh aturan ini di `static/css/app.css`, **bukan** di `<style>` inline:

```css
[x-cloak] { display: none !important; }
```

Dengan `style-src 'self'`, `<style>` inline diblokir (tes: "Applying inline style
violates ... style-src"). `x-show` sendiri tetap jalan karena mengubah gaya lewat JS.

## static/js/alpine-components.js

```js
document.addEventListener("alpine:init", () => {
  Alpine.data("dropdown", () => ({
    open: false,
    toggle() { this.open = !this.open; },
    close() { this.open = false; },
  }));
});
```

Satu file untuk komponen kecil; pecah per fitur bila membesar, semuanya dimuat sebelum Alpine.

## CSP Django 6

```python
from django.utils.csp import CSP
SECURE_CSP = {
    "default-src": [CSP.SELF],
    "script-src": [CSP.SELF],          # tanpa 'unsafe-eval'
    "style-src": [CSP.SELF],
}
```

Dengan build CSP tidak perlu `'unsafe-eval'` dan tidak perlu nonce selama tidak ada
`<script>` inline.
