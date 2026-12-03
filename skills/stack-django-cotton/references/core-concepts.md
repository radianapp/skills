# Django-Cotton: Core Concepts

Semua contoh diuji di Django 6.1.3 dengan django-cotton 2.9.0.

## Slot default dan named slot

```html
<!-- cotton/ui/card.html -->
<article class="card">{{ slot }}</article>
```

```html
<!-- cotton/card/index.html: slot bernama bersifat opsional -->
<article class="card">
  {% if header %}<header>{{ header }}</header>{% endif %}
  <div>{{ slot }}</div>
  {% if footer %}<footer>{{ footer }}</footer>{% endif %}
</article>
```

```html
<c-card>
  <c-slot name="header"><h3>Judul</h3></c-slot>
  <p>Konten utama masuk ke slot default.</p>
  <c-slot name="footer"><c-ui.button variant="ghost">Batal</c-ui.button></c-slot>
</c-card>
```

HTML dikirim lewat named slot, bukan lewat string atribut.

## Atribut: statis, variabel, tipe Python

| Tulisan | Hasil |
|---|---|
| `title="Judul"` | string `"Judul"` |
| `count="7"` | string `"7"` (bukan angka) |
| `:count="total_count"` | variabel konteks, tipe aslinya |
| `:opts="['a','b']"` | list Python |
| `:config="{'open': False}"` | dict Python |
| `:is_positive="True"` | boolean |
| `required` | boolean True |

## `<c-vars>`: default dan konfigurasi

Yang dideklarasikan di `<c-vars>` bisa dipakai sebagai `{{ nama }}` dan **tidak** masuk `attrs`.

```html
<!-- cotton/ui/badge.html -->
<c-vars variant="primary" dot=False />
<span class="badge badge--{{ variant }}"{% if dot %} data-dot{% endif %}>{{ slot }}</span>
```

`<c-ui.badge dot>` dan `<c-ui.badge :dot="True">` sama-sama menyalakan `dot`.

## `{{ attrs }}` dan class:merge

Atribut yang tidak dideklarasikan masuk `attrs` (termasuk `class`, `id`, `hx-*`, `data-*`).
Karena itu `class="btn" {{ attrs }}` menghasilkan dua atribut `class` bila parent mengirim
class (terbukti: `class="btn btn--primary" class="w-full"`). Pola yang benar:

```html
<!-- cotton/ui/button.html -->
<c-vars class:merge="btn" variant="primary" type="button" />
<button type="{{ type }}" class="{{ class }} btn--{{ variant }}" {{ attrs }}>{{ slot }}</button>
```

```html
<c-ui.button class="w-full" hx-get="/x">Muat</c-ui.button>
<!-- <button type="button" class="btn w-full btn--primary" hx-get="/x">Muat</button> -->
```

`class` yang digabung tidak ikut `attrs`, jadi tulis `class="{{ class }}"` sendiri.

## Boolean yang dirender manual

```html
<!-- cotton/form/input.html -->
<c-vars type="text" required=False />
<input type="{{ type }}"{% if required %} required{% endif %} {{ attrs }}>
```

Tanpa `required=False` di `<c-vars>`, `required` juga ada di `attrs` dan tercetak dua kali
(`required required`).

## Meneruskan atribut ke komponen bersarang

```html
<!-- cotton/ui/wrap.html -->
<c-ui.button :attrs="attrs">{{ slot }}</c-ui.button>
```

`<c-ui.wrap hx-get="/w" id="w1">` meneruskan `hx-get` dan `id` ke tombol (terbukti).

## Compound component

```
cotton/card/index.html   → <c-card>
cotton/card/header.html  → <c-card.header>
```

```html
<c-card class="x"><c-card.header>H</c-card.header>body</c-card>
```

Pakai untuk komponen dengan tiga sub-bagian atau lebih.

## Komponen dinamis

```html
<c-component is="ui.a" />
<c-component :is="nama_komponen" />
```

## Portal: script atau CSS milik komponen

```html
<!-- layouts/base.html -->
<head><c-portal name="head" /></head>

<!-- cotton/ui/tip.html -->
<span {{ attrs }}>{{ slot }}</span>
<c-portal to="head"><script src="{% static 'js/tip.js' %}"></script></c-portal>
```

Dua `<c-ui.tip>` di halaman menghasilkan satu `<script>` (terbukti). Script harus berkas
statis; script inline tetap diblokir CSP.

## Isolasi

Lihat `setup.md`. Dengan isolasi, kirim data eksplisit: `<c-ui.row :item="item" />`.
