# HTMX: Setup, Atribut Inti, CRUD, Live Search

Diuji: htmx.org 2.0.11, django-htmx 1.29.0, Django 6.1.3.

## 1. Instalasi

```bash
uv add "django-htmx>=1.29"
```

```python
# config/settings/base.py
INSTALLED_APPS = [..., "django_htmx"]
MIDDLEWARE = [
    ...,
    "django_htmx.middleware.HtmxMiddleware",  # setelah SessionMiddleware, sebelum view
]
```

`request.htmx` bernilai truthy untuk request HTMX. Properti yang tersedia: `boosted`, `current_url`, `current_url_abs_path`, `history_restore_request`, `prompt`, `target`, `trigger`, `trigger_name`, `triggering_event`, `request_type`, `source`.

Helper respons (`django_htmx.http`): `HttpResponseClientRedirect`, `HttpResponseClientRefresh`, `HttpResponseLocation`, `HttpResponseStopPolling`, `HTMX_STOP_POLLING`, `retarget`, `reswap`, `reselect`, `push_url`, `replace_url`, `trigger_client_event(response, name, params, after="receive"|"swap"|"settle")`.

### Self-host HTMX (disarankan)

```bash
npm pack htmx.org@2.0.11   # ambil dist/htmx.min.js
# taruh di static/vendor/htmx/htmx-2.0.11.min.js
```

Jika memakai CDN, pin versi penuh dan tambahkan SRI. Hash `htmx.min.js` 2.0.11 yang diuji:

```html
<script src="https://unpkg.com/htmx.org@2.0.11/dist/htmx.min.js"
        integrity="sha384-2OatzQy1H+Zd/IIrjr1TcuDGqLXeHhbooAyJY1KdQMKnr4LZ22k31GBLdYKHmVjg"
        crossorigin="anonymous"></script>
```

Hitung ulang hash saat mengganti versi: `openssl dgst -sha384 -binary htmx.min.js | openssl base64 -A`.

## 2. Base Template

```html
{# templates/base.html #}
{% load static %}
<!doctype html>
<html lang="id">
<head>
  <meta charset="utf-8">
  <meta name="htmx-config" content='{
    "allowEval": false,
    "allowScriptTags": false,
    "selfRequestsOnly": true,
    "includeIndicatorStyles": false,
    "historyCacheSize": 0,
    "responseHandling": [
      {"code": "204", "swap": false},
      {"code": "[23]..", "swap": true},
      {"code": "422", "swap": true, "error": false},
      {"code": "[45]..", "swap": false, "error": true}
    ]
  }'>
  <link rel="stylesheet" href="{% static 'css/app.css' %}">
  <script src="{% static 'vendor/htmx/htmx-2.0.11.min.js' %}" defer></script>
  <script src="{% static 'js/htmx-init.js' %}" defer></script>
</head>
<body hx-headers='{"X-CSRFToken": "{{ csrf_token }}"}'>
  {% block content %}{% endblock %}
  <div id="toast-container" aria-live="polite"></div>
  <dialog id="modal"><div id="modal-content"></div></dialog>
</body>
</html>
```

Penjelasan konfigurasi:

- `responseHandling`: tanpa entri `422`, respons 422 **tidak** di-swap (default HTMX 2 menolak semua 4xx/5xx). Dengan entri ini, form invalid menampilkan fragment error dan 5xx tetap memicu `htmx:responseError`.
- `allowEval: false`: mematikan `hx-on:*`, filter `hx-trigger` ber-JS, dan `js:` di `hx-vals`. Wajib jika CSP tanpa `unsafe-eval`.
- `includeIndicatorStyles: false`: HTMX tidak menyisipkan `<style>` inline (melanggar `style-src` ketat). Tulis sendiri:

```css
/* static/css/app.css */
.htmx-indicator { display: none; }
.htmx-request .htmx-indicator, .htmx-request.htmx-indicator { display: inline; }
```

- `historyCacheSize: 0`: HTMX menyimpan snapshot halaman di localStorage untuk tombol Back. Matikan jika halaman memuat data sensitif.
- CSRF lewat `hx-headers` di `<body>`: berlaku untuk semua request HTMX di halaman, termasuk DELETE dan POST non-form. Diuji dengan `CsrfViewMiddleware`: tanpa header 403, dengan header 200.

```javascript
// static/js/htmx-init.js  (tanpa inline handler, aman untuk CSP script-src 'self')
document.addEventListener("htmx:responseError", (e) => {
  const status = e.detail.xhr.status;
  const msg = status === 403 ? "Sesi atau CSRF tidak valid. Muat ulang halaman."
            : status >= 500 ? "Terjadi kesalahan di server."
            : `Permintaan gagal (${status}).`;
  document.dispatchEvent(new CustomEvent("showToast", { detail: { message: msg, type: "error" } }));
});

// Buka modal setelah form dimuat ke #modal-content; tutup lewat event dari server
document.addEventListener("htmx:afterSwap", (e) => {
  if (e.detail.target.id === "modal-content") document.getElementById("modal").showModal();
});
document.addEventListener("closeModal", () => document.getElementById("modal").close());
```

## 3. Atribut Inti

| Atribut | Fungsi |
|---|---|
| `hx-get` / `hx-post` / `hx-delete` | Kirim request |
| `hx-put` / `hx-patch` | Hindari untuk form (lihat jebakan PATCH di bawah) |
| `hx-target` | Elemen yang di-update (`this`, `closest tr`, `next .x`, `#id`) |
| `hx-swap` | `innerHTML` (default), `outerHTML`, `beforeend`, `afterbegin`, `delete`, `none`, plus modifier `settle:`, `show:` |
| `hx-trigger` | Pemicu event: `keyup changed delay:300ms`, `revealed`, `intersect once`, `every 10s`, `load` |
| `hx-include` / `hx-vals` / `hx-headers` | Tambah nilai request (jangan pakai `js:` jika `allowEval: false`) |
| `hx-indicator` / `hx-disabled-elt` | Loading state, cegah klik ganda |
| `hx-push-url` / `hx-replace-url` | Riwayat browser |
| `hx-confirm` | Konfirmasi native sebelum request |
| `hx-boost` | Upgrade link dan form biasa menjadi AJAX |
| `hx-disable` | HTMX diabaikan di elemen ini dan turunannya (untuk konten user) |

### Jebakan PATCH/PUT di Django

Diuji: `hx-patch` dengan `hx-vals='{"name":"x"}'` mengirim body `name=x`, tetapi `request.POST` kosong di Django. Pilih salah satu:

```python
# Pilihan 1 (disarankan): endpoint update memakai POST
@login_required
@require_POST
def item_update(request, pk): ...

# Pilihan 2: tetap PATCH, parse body sendiri
from django.http import QueryDict
data = QueryDict(request.body)
form = ItemForm(data, instance=item)
```

## 4. CRUD dengan Partial

```html
{# templates/items/list.html #}
{% extends "base.html" %}
{% block content %}
{% partialdef item %}
<li id="item-{{ item.pk }}">
  <span>{{ item.name }}</span>
  <button hx-get="{% url 'items:edit' item.pk %}" hx-target="#item-{{ item.pk }}" hx-swap="outerHTML">Edit</button>
  <button hx-delete="{% url 'items:delete' item.pk %}" hx-target="#item-{{ item.pk }}" hx-swap="outerHTML"
          hx-confirm="Yakin hapus?">Hapus</button>
</li>
{% endpartialdef %}

{% partialdef create-form %}
<form id="create-form" hx-post="{% url 'items:create' %}" hx-target="#item-list" hx-swap="afterbegin">
  {{ form.as_p }}
  <button type="submit">Tambah</button>
</form>
{% endpartialdef %}

{% partial create-form %}
<ul id="item-list">{% for item in items %}{% partial item %}{% endfor %}</ul>
{% endblock %}
```

Catatan: `{% csrf_token %}` tidak perlu di form HTMX karena `hx-headers` di `<body>`. Tetap pakai di form non-HTMX (fallback tanpa JS).

```python
# apps/items/views.py
@login_required
@require_POST
def item_create(request):
    form = ItemForm(request.POST)
    if not form.is_valid():
        # 422: fragment form berisi error. Wajib ada entri responseHandling 422.
        response = render(request, "items/list.html#create-form", {"form": form}, status=422)
        return retarget(reswap(response, "outerHTML"), "#create-form")
    item = ItemService.create(user=request.user, data=form.cleaned_data)
    return render(request, "items/list.html#item", {"item": item})

@login_required
@require_http_methods(["DELETE"])
def item_delete(request, pk):
    item = get_object_or_404(Item, pk=pk, owner=request.user)  # 404 untuk milik orang lain
    item.delete()
    return HttpResponse("")  # 200 kosong + outerHTML = elemen terhapus (diuji)
```

`retarget` dan `reswap` dibutuhkan karena target sukses (`#item-list`, `afterbegin`) berbeda dari target error (form itu sendiri).

Inline edit memakai POST:

```python
@login_required
def item_edit(request, pk):
    item = get_object_or_404(Item, pk=pk, owner=request.user)
    if request.method == "POST":
        form = ItemForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            return render(request, "items/list.html#item", {"item": item})
        return render(request, "items/list.html#edit-form", {"form": form, "item": item}, status=422)
    return render(request, "items/list.html#edit-form", {"form": ItemForm(instance=item), "item": item})
```

## 5. Live Search

```html
<input type="search" name="q" placeholder="Cari..."
       hx-get="{% url 'articles:search' %}"
       hx-trigger="input changed delay:300ms, search"
       hx-target="#search-results"
       hx-indicator="#search-spinner"
       hx-push-url="false">
<span id="search-spinner" class="htmx-indicator">Mencari...</span>
<div id="search-results"></div>
```

```python
@vary_on_headers("HX-Request")
def search(request):
    q = request.GET.get("q", "").strip()
    results = ArticleSelector.search(q=q) if len(q) >= 2 else []
    return render(request, "articles/search.html#results", {"results": results, "q": q})
```

`Vary: HX-Request` wajib jika URL yang sama melayani halaman penuh dan fragment, agar cache browser dan proxy tidak menyajikan fragment sebagai halaman (lihat `keamanan-auth-csp.md`).
