# Django-Cotton: Layout dan Partial HTMX

## Layout tanpa block

`{% block %}` di dalam komponen tidak bisa dioverride dari halaman: judul tetap default
(terbukti). Pakai variabel dan portal.

```html
<!-- cotton/layouts/base.html -->
{% load static %}
<!DOCTYPE html>
<html lang="id" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <c-vars title="" />
  <title>{% if title %}{{ title }} — {% endif %}Nama Aplikasi</title>
  <link rel="stylesheet" href="{% static 'css/app.css' %}">
  <script defer src="{% static 'js/htmx.min.js' %}"></script>
  <c-portal name="head" />
</head>
<body hx-headers='{"X-CSRFToken": "{{ csrf_token }}"}'>
  <a href="#main-content" class="visually-hidden">Lewati navigasi</a>
  {{ slot }}
</body>
</html>
```

CSRF lewat `hx-headers` di `<body>`; jangan menulis `<script>` inline (CSP). Konfigurasi
htmx (`htmx-config`) dan JS statis mengikuti `stack-htmx`.

```html
<!-- cotton/layouts/guest.html -->
<c-vars title="" />
<c-layouts.base :title="title">
  <main id="main-content">{{ slot }}</main>
</c-layouts.base>
```

```html
<!-- login.html -->
<c-layouts.guest title="Masuk">
  <h1>Masuk</h1>
  ...
</c-layouts.guest>
```

Script atau CSS per halaman: `<c-portal to="head">...</c-portal>` di halaman atau komponen.
Penerusan variabel lewat beberapa layout memakai `:title="title"` (isolasi tidak mewarisinya).

Untuk dialog, notifikasi, dan app shell, ikuti design system proyek (`stack-dasa-ui`) dan
pola modal di `stack-htmx`; jangan memakai `hx-on::after-request` inline.

## render_component: partial HTMX dari view

```python
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
from django_cotton import render_component


@require_POST
def item_update(request, pk):
    item = get_object_or_404(Item, pk=pk, owner=request.user)
    form = ItemForm(request.POST, instance=item)
    if form.is_valid():
        item = form.save()
        return HttpResponse(render_component(request, "ui.item-row", id=item.pk, name=item.name))
    return HttpResponse(
        render_component(request, "form.item-form", form=form, item_id=pk),
        status=422,
    )
```

- Nama: titik untuk folder, tanda hubung untuk garis bawah (`ui.item-row` →
  `cotton/ui/item_row.html`). Hasilnya `str`, dibungkus `HttpResponse`.
- `{% csrf_token %}` di dalam komponen jalan karena `request` diteruskan (terbukti).
- Status 422 memerlukan `responseHandling` HTMX (lihat `stack-htmx`).
- Form Django 5+ menambah `aria-invalid` dan `aria-describedby` otomatis; `{{ form.as_div }}`
  menghasilkan error di `id_<field>_error`.

## Alternatif: partialdef Django 6

Untuk fragmen yang bagian dari satu halaman, `{% partialdef %}` boleh berisi tag Cotton
(terbukti):

```html
{% partialdef row %}<ul>{% for i in items %}<li><c-ui.badge>{{ i.n }}</c-ui.badge></li>{% endfor %}</ul>{% endpartialdef %}
```

```python
return render(request, "items/list.html#row", {"items": items})
```

Pilih `render_component` bila fragmen adalah komponen yang dipakai ulang di banyak halaman,
`partialdef` bila fragmen milik satu template.
