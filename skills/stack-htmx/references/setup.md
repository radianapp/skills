# HTMX: Setup

## 2. Setup

### CDN (Development)

```html
<script src="https://unpkg.com/htmx.org@2"></script>
```

### Django Integration — `django-htmx`

```bash
uv add django-htmx
```

```python
# settings/base.py
INSTALLED_APPS = [
    ...
    "django_htmx",
]

MIDDLEWARE = [
    ...
    "django_htmx.middleware.HtmxMiddleware",  # Tambahkan setelah SecurityMiddleware
]
```

Middleware ini menambahkan `request.htmx` — objek dengan properti:
- `request.htmx` → `True` jika request dari HTMX
- `request.htmx.boosted` → `True` jika dari `hx-boost`
- `request.htmx.target` → ID elemen target
- `request.htmx.trigger` → ID elemen pemicu
- `request.htmx.current_url` → URL saat ini di browser

---

## 3. Atribut Inti

### Referensi Cepat

| Atribut | Fungsi |
|---------|--------|
| `hx-get="<url>"` | Kirim GET ke URL |
| `hx-post="<url>"` | Kirim POST ke URL |
| `hx-put="<url>"` | Kirim PUT ke URL |
| `hx-patch="<url>"` | Kirim PATCH ke URL |
| `hx-delete="<url>"` | Kirim DELETE ke URL |
| `hx-target="<selector>"` | Elemen yang di-update |
| `hx-swap="<strategy>"` | Cara konten ditukar |
| `hx-trigger="<event>"` | Event pemicu request |
| `hx-include="<selector>"` | Sertakan nilai elemen lain |
| `hx-indicator="<selector>"` | Elemen loading indicator |
| `hx-push-url="true"` | Update URL browser |
| `hx-replace-url="<url>"` | Ganti URL tanpa push history |
| `hx-confirm="<message>"` | Konfirmasi sebelum request |
| `hx-disable` | Nonaktifkan HTMX sementara |
| `hx-vals='{"key": "val"}'` | Tambah nilai ekstra ke request |
| `hx-headers='{"X-Key": "val"}'` | Tambah HTTP header |
| `hx-boost="true"` | Upgrade link/form ke AJAX |

---

## 4. Swap Strategies

```html
<!-- innerHTML (default) — ganti konten dalam target -->
<div hx-get="/items" hx-swap="innerHTML"></div>

<!-- outerHTML — ganti elemen target itu sendiri -->
<tr hx-get="/row/1" hx-swap="outerHTML"></tr>

<!-- beforeend — append di akhir target (infinite scroll, list) -->
<ul id="list" hx-get="/more" hx-swap="beforeend"></ul>

<!-- afterbegin — prepend di awal target (notifikasi baru) -->
<ul id="feed" hx-post="/post" hx-swap="afterbegin"></ul>

<!-- delete — hapus elemen target -->
<tr hx-delete="/item/1" hx-swap="delete" hx-target="closest tr"></tr>

<!-- none — tidak ada swap (untuk side-effects saja) -->
<button hx-post="/track-click" hx-swap="none">Klik</button>

<!-- Modifier: settle delay -->
<div hx-get="/data" hx-swap="innerHTML settle:200ms"></div>

<!-- Modifier: scroll setelah swap -->
<div hx-get="/data" hx-swap="innerHTML show:top"></div>
```

---

## 5. Trigger Patterns

```html
<!-- Default: click (button), change (input/select), submit (form) -->
<button hx-post="/action">Klik</button>

<!-- Custom event -->
<input hx-get="/search" hx-trigger="keyup changed delay:300ms" name="q">

<!-- Load — jalankan saat elemen dimuat (lazy load) -->
<div hx-get="/expensive-data" hx-trigger="load"></div>

<!-- Revealed — jalankan saat elemen masuk viewport (infinite scroll) -->
<div hx-get="/next-page" hx-trigger="revealed"></div>

<!-- Polling -->
<div hx-get="/live-status" hx-trigger="every 5s"></div>

<!-- Intersect — saat elemen terlihat di viewport -->
<div hx-get="/analytics" hx-trigger="intersect once"></div>

<!-- From — trigger dari elemen lain -->
<input id="search-input" name="q">
<div hx-get="/results" hx-trigger="keyup from:#search-input delay:300ms"></div>

<!-- Multiple trigger -->
<div hx-get="/data" hx-trigger="click, keyup[key=='Enter'] from:#input"></div>
```

---

## 6. Pattern: CRUD dengan HTMX + Django

### List + Inline Create

```html
<!-- templates/items/list.html -->
{% extends "base.html" %}
{% block content %}
<h1>Items</h1>

<!-- Form create -->
<form hx-post="{% url 'items:create' %}"
      hx-target="#item-list"
      hx-swap="afterbegin"
      hx-on::after-request="if(event.detail.successful) this.reset()">
  {% csrf_token %}
  <input type="text" name="name" placeholder="Nama item" required>
  <button type="submit">Tambah</button>
</form>

<!-- List -->
<ul id="item-list">
  {% for item in items %}
    {% include "items/_item.html" %}
  {% endfor %}
</ul>
{% endblock %}
```

```html
<!-- templates/items/_item.html (fragment) -->
<li id="item-{{ item.pk }}">
  <span>{{ item.name }}</span>
  <button hx-delete="{% url 'items:delete' item.pk %}"
          hx-target="#item-{{ item.pk }}"
          hx-swap="outerHTML"
          hx-confirm="Yakin hapus?">
    Hapus
  </button>
  <button hx-get="{% url 'items:edit_form' item.pk %}"
          hx-target="#item-{{ item.pk }}"
          hx-swap="outerHTML">
    Edit
  </button>
</li>
```

```python
# views.py
from django_htmx.http import retarget, reswap
from django.http import HttpResponse

@login_required
@require_POST
def item_create(request):
    form = ItemForm(request.POST)
    if form.is_valid():
        item = ItemService.create(user=request.user, data=form.cleaned_data)
        return render(request, "items/_item.html", {"item": item})
    # Error: kembalikan form dengan pesan error, status 422
    return render(request, "items/_create_form.html", {"form": form}, status=422)

@login_required
@require_http_methods(["DELETE"])
def item_delete(request, pk):
    item = get_object_or_404(Item, pk=pk, owner=request.user)
    item.delete()
    return HttpResponse("")  # Kosong = elemen terhapus (swap outerHTML)
```

### Inline Edit (Click-to-Edit Pattern)

```html
<!-- Mode view -->
<div id="item-{{ item.pk }}">
  <span>{{ item.name }}</span>
  <button hx-get="{% url 'items:edit_form' item.pk %}"
          hx-target="#item-{{ item.pk }}"
          hx-swap="outerHTML">Edit</button>
</div>
```

```html
<!-- Mode edit (_edit_form.html) -->
<form id="item-{{ item.pk }}"
      hx-patch="{% url 'items:update' item.pk %}"
      hx-target="#item-{{ item.pk }}"
      hx-swap="outerHTML">
  {% csrf_token %}
  <input type="text" name="name" value="{{ item.name }}" autofocus>
  <button type="submit">Simpan</button>
  <button type="button"
          hx-get="{% url 'items:detail_fragment' item.pk %}"
          hx-target="#item-{{ item.pk }}"
          hx-swap="outerHTML">Batal</button>
</form>
```

---

## 7. Pattern: Live Search

```html
<!-- templates/search.html -->
<input type="search"
       name="q"
       placeholder="Cari..."
       hx-get="{% url 'search:results' %}"
       hx-trigger="keyup changed delay:300ms, search"
       hx-target="#search-results"
       hx-indicator="#search-spinner">

<span id="search-spinner" class="htmx-indicator">Mencari...</span>

<div id="search-results">
  <!-- Diisi oleh HTMX -->
</div>
```

```python
# views.py
def search_results(request):
    q = request.GET.get("q", "").strip()
    if not q or len(q) < 2:
        return HttpResponse("")  # Kosongkan hasil
    results = ArticleSelector.search(q=q)
    return render(request, "search/_results.html", {"results": results, "q": q})
```

---

