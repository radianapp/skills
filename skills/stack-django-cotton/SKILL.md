---
name: stack-django-cotton
description: >-
  Panduan komponen template Django-Cotton 2.9 di Django 6: struktur direktori dan
  penamaan, c-vars, proxy attrs untuk atribut HTMX, class:merge, slot, portal, layout
  tanpa block/extends, isolasi context, render_component sebagai partial HTMX dengan
  status 422, dan kompatibilitas CSP. Pakai saat membuat, merapikan, atau meninjau
  komponen UI di template Django, layout halaman, atau partial HTMX berbasis Cotton,
  atau saat user menyebut django-cotton, c-vars, atau render_component.
metadata:
  version: "3.0.1"
  status: active
  domain: stack
  type: knowledge
  phase: build
  roles: "developer, designer"
  tags: "django-cotton, components, templates, htmx, csp, design-system"
  inputs: "template Django dan design system proyek"
  outputs: "komponen Cotton dan layout yang kompatibel CSP"
  requires: ""
  next: "stack-htmx"
  dependencies: "django-cotton 2.9, Django 6.x"
  limitations: "Hanya template server-side Django; nama kelas Dasa UI di contoh dicek terhadap sumber v2 tetapi tidak dirender di browser"
  example: "Buat komponen Cotton tombol dan modal yang meneruskan atribut hx-*"
  last-reviewed: "2026-12-03"
---
# Django-Cotton

> Prinsip dan jebakan di file ini selalu berlaku. Detail ada di `references/`; baca yang
> sedang dikerjakan. Konvensi proyek (`AGENTS.md`, ADR) menang bila berbeda.

## 1. Prinsip Utama

1. **Component first:** UI yang dipakai lebih dari sekali menjadi komponen Cotton.
2. **Satu komponen, satu tanggung jawab;** susun dari komponen kecil.
3. **`{{ attrs }}` untuk HTMX:** komponen interaktif meneruskan atribut `hx-*` lewat `{{ attrs }}`.
4. **`<c-vars>` untuk default** dan konfigurasi internal; yang dideklarasikan di sana tidak masuk `attrs`.
5. **`class:merge` untuk class:** jangan menulis `class="..." {{ attrs }}` bila parent boleh mengirim `class`.
6. **Token design system** dari proyek (mis. Dasa UI), bukan style inline.
7. **Tanpa Python:** komponen adalah file HTML; buat templatetag hanya bila Cotton tidak bisa.
8. **Isolasi context:** set `COTTON_ISOLATE_BY_DEFAULT = True` di proyek baru; data dikirim eksplisit lewat atribut.
9. **CSP:** tanpa `<script>` inline, `onclick`, atau `hx-on` di komponen dan layout.

## 2. Jebakan yang Terbukti (django-cotton 2.9.0, Django 6.1.3)

| Jebakan | Gejala | Solusi |
|---|---|---|
| `class="btn" {{ attrs }}` dan parent mengirim `class="w-full"` | Dua atribut `class`; browser membuang yang kedua | `<c-vars class:merge="btn" />` dan `class="{{ class }}"`, **tanpa** `class` di `attrs` |
| `{% if required %}required{% endif %} {{ attrs }}` tanpa deklarasi `required` | Output `required required` | Deklarasi `required=False` di `<c-vars>` |
| `{% block title %}` di layout komponen | Block tidak dioverride, judul tetap default | `<c-vars title="" />` dan `<title>{{ title }}</title>`, atau portal |
| Konteks bocor ke komponen (`{% for item %}`, view context) | Komponen membaca `item` tanpa dikirim | `COTTON_ISOLATE_BY_DEFAULT = True`; `request`, `csrf_token` tetap tersedia |
| `{{ attrs }}` ditulis di dalam tag `<c-...>` | Tercetak sebagai teks literal | `:attrs="attrs"` untuk meneruskan ke komponen bersarang |
| Atribut statis dianggap angka atau boolean | `count="7"` adalah string `"7"` | Pakai `:count="7"` untuk tipe Python |
| `<script>` CSRF inline dan `hx-on::...` di layout | Diblokir CSP | `hx-headers` di `<body>` dan JS statis (`stack-htmx`) |
| Script komponen ditulis di layout | Layout membengkak | `<c-portal to="head">`; script yang sama tidak dobel |
| `COTTON_DIR` tidak diset dan file di folder lain | Komponen tidak ditemukan | Default `templates/cotton/` |

## 3. Panduan Detail

| File | Isi | Baca saat |
|---|---|---|
| `references/setup.md` | Install, settings, struktur direktori, penamaan | menyiapkan Cotton |
| `references/core-concepts.md` | Slot, attrs, c-vars, class:merge, atribut dinamis, boolean, compound, portal | membuat komponen |
| `references/layout-pattern.md` | Layout dengan title dan portal, CSRF, `render_component`, partialdef, 422 | membuat layout atau partial HTMX |
| `references/contoh-komponen-standar-cotton.md` | Button, badge, alert, field, stat card, empty state, pola HTMX | butuh contoh jadi |

## 4. Do & Don't

```html
<!-- DO: class:merge + attrs -->
<c-vars class:merge="btn" variant="primary" type="button" />
<button type="{{ type }}" class="{{ class }} btn--{{ variant }}" {{ attrs }}>{{ slot }}</button>

<!-- DO: kirim data eksplisit dan bertipe -->
<c-dashboard.stat-card title="Total" :value="total_count" :is_positive="True" />

<!-- DO: named slot untuk HTML -->
<c-card><c-slot name="header"><h3>Judul</h3></c-slot>Konten</c-card>
```

```html
<!-- DON'T: class dan attrs bersamaan tanpa merge -->
<button class="btn" {{ attrs }}>{{ slot }}</button>

<!-- DON'T: block di layout komponen -->
<title>{% block title %}{% endblock %}</title>

<!-- DON'T: style, onclick, hx-on, script inline (CSP) -->
<button style="background: navy" onclick="save()">Simpan</button>
```

## 5. Checklist

- [ ] Komponen di `templates/cotton/`, nama file `snake_case.html`
- [ ] Default di `<c-vars>`; `class:merge` bila `class` bisa dikirim parent
- [ ] Boolean yang dirender manual dideklarasikan di `<c-vars>` (tidak ganda di `attrs`)
- [ ] Komponen interaktif memakai `{{ attrs }}`
- [ ] Layout memakai variabel `title` dan portal, bukan `{% block %}`
- [ ] `COTTON_ISOLATE_BY_DEFAULT = True` dan data dikirim lewat atribut
- [ ] Tanpa `style=`, `onclick`, `hx-on`, atau `<script>` inline
- [ ] Partial HTMX lewat `render_component` atau `{% partialdef %}`; error form status `422`
- [ ] `aria-label` pada elemen interaktif tanpa teks
- [ ] Laporan menyebut apa yang tidak diuji di browser

## 6. Referensi Cepat

| Kebutuhan | Sintaks |
|---|---|
| Komponen | `<c-nama />`, `<c-folder.nama />`, `<c-card.header>` |
| Default | `<c-vars key="default" />` |
| Merge class | `<c-vars class:merge="btn" />` |
| Variabel / tipe Python | `:var="django_var"`, `:opts="['a','b']"` |
| Boolean true | `<c-comp required />` atau `:required="True"` |
| Named slot | `<c-slot name="header">HTML</c-slot>` |
| Teruskan semua atribut | `{{ attrs }}`, atau `:attrs="attrs"` ke komponen bersarang |
| Komponen dinamis | `<c-component :is="nama" />` |
| Portal | `<c-portal name="head" />` (tujuan), `<c-portal to="head">...</c-portal>` |
| Dari view | `render_component(request, "ui.item-row", id=1)` |

*Stack: Django 6 + django-cotton 2.9 + HTMX 2. Lihat `stack-htmx`, `stack-dasa-ui`.*
