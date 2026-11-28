# Django-Cotton: Layout Pattern

## 6. Layout Pattern

Cotton menggantikan `{% extends %}` + `{% block %}` dengan composition yang lebih fleksibel.

```html
<!-- cotton/layouts/base.html — Layout paling dasar (Dasa UI v2 disalin ke static/dasa/v2/) -->
{% load static %}
<!DOCTYPE html>
<html lang="id" data-theme="light">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <title>{% block title %}{% endblock %} — Nama Aplikasi</title>
  <link rel="stylesheet" href="{% static 'dasa/v2/styles.css' %}">
  <script src="{% static 'dasa/v2/dasa-ui.js' %}" defer></script>
  <script src="{% static 'js/htmx.min.js' %}" defer></script>
  <meta name="csrf-token" content="{{ csrf_token }}">
  <script>
    document.addEventListener("htmx:configRequest", (e) => {
      e.detail.headers["X-CSRFToken"] =
        document.querySelector("meta[name=csrf-token]").content;
    });
  </script>
  {{ head }}
</head>
<body>
  <a href="#main-content" class="visually-hidden">Lewati navigasi</a>
  {{ slot }}
</body>
</html>
```

```html
<!-- cotton/layouts/guest.html — Layout halaman publik/auth -->
<c-layouts.base>
  <c-slot name="head">{{ head }}</c-slot>
  <main id="main-content" class="stack">
    {{ slot }}
  </main>
</c-layouts.base>
```

```html
<!-- cotton/layouts/app.html — App shell Dasa UI v2: sidebar permanen >=1024px, drawer di bawahnya -->
<c-layouts.base>
  <c-slot name="head">{{ head }}</c-slot>
  <div class="app-shell">
    <aside class="sidebar">
      <div class="sidebar__brand">{{ brand }}</div>
      <nav class="sidebar__nav">{{ sidebar }}</nav>
    </aside>
    <div class="sidebar-backdrop"></div>
    <header class="app-topbar">
      <button type="button" class="sidebar-toggle" aria-label="Menu">☰</button>
      {{ topbar }}
    </header>
    <main id="main-content" class="app-main">
      <dialog id="dialog"><div id="dialog-content"></div></dialog>
      {{ slot }}
    </main>
  </div>
</c-layouts.base>
```

> Notifikasi memakai `DasaUI.toast(pesan, {type, title, duration, position})`, bukan
> kontainer toast buatan sendiri. Atribut pembuka/penutup `<dialog>` ikuti `dasa-ui.js`
> versi yang dipakai (lihat skill `stack-dasa-ui`).

```html
<!-- Penggunaan layout di view template -->

<!-- Halaman login -->
<!-- login.html -->
<c-layouts.guest>
  <section class="card card--form">
    <h1 class="text--h2 text-center">Masuk</h1>
    <c-form.field label="Email" name="email" type="email" required />
    <c-form.field label="Sandi" name="password" type="password" required />
    <c-ui.button variant="primary" type="submit">Masuk</c-ui.button>
  </section>
</c-layouts.guest>

<!-- Dashboard page -->
<!-- dashboard.html -->
<c-layouts.app>
  <c-slot name="sidebar">
    <c-nav.sidebar :user="request.user" active_page="dashboard" />
  </c-slot>
  <c-slot name="topbar">
    <h1 class="text--h3">Dashboard</h1>
    <c-ui.button variant="primary" hx-get="/items/create" hx-target="#dialog-content"
      hx-on::after-request="document.getElementById('dialog').showModal()">
      Tambah Item
    </c-ui.button>
  </c-slot>

  <!-- Konten utama -->
  <div class="grid grid--3">
    <c-dashboard.stat-card title="Total Item" :value="total_items" icon="📦" />
    <c-dashboard.stat-card title="Aktif" :value="active_items" icon="✅" />
    <c-dashboard.stat-card title="Pending" :value="pending_items" icon="⏳" />
  </div>

  <c-card>
    <c-card.header>
      <h3>Daftar Item</h3>
    </c-card.header>
    <c-card.body>
      <div id="item-list">
        {% for item in items %}
          {% include "app/_item_row.html" %}
        {% endfor %}
      </div>
    </c-card.body>
  </c-card>
</c-layouts.app>
```

---

## 7. `render_component()` — Cotton sebagai HTMX Partial

Gunakan `render_component()` untuk mengembalikan Cotton component langsung dari Django view — tanpa perlu file fragment terpisah.

```python
# views.py
from django_cotton import render_component
from django.http import HttpResponse
from django.shortcuts import get_object_or_404

@login_required
def item_detail_fragment(request, pk):
    """Kembalikan fragment item untuk HTMX swap."""
    item = get_object_or_404(Item, pk=pk, owner=request.user)
    return HttpResponse(
        render_component(request, "ui.item-row",  # → cotton/ui/item_row.html
            id=item.pk,
            name=item.name,
            status=item.status,
        )
    )

@login_required
@require_POST
def item_update(request, pk):
    item = get_object_or_404(Item, pk=pk, owner=request.user)
    form = ItemForm(request.POST, instance=item)
    if form.is_valid():
        item = form.save()
        return HttpResponse(
            render_component(request, "ui.item-row",
                id=item.pk,
                name=item.name,
                status=item.status,
            )
        )
    # Error: kembalikan form dengan error, status 422
    return HttpResponse(
        render_component(request, "form.item-form",
            form=form, item_id=pk,
        ),
        status=422,
    )
```

---

