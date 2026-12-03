# HTMX: Infinite Scroll, Modal, Validasi, Header, Loading, CSRF, Event

Diuji di Chromium + HTMX 2.0.11 + Django 6.1.3.

## 1. Infinite Scroll

Jebakan: pola lama (sentinel di luar daftar, `hx-swap="beforeend"`) hanya memuat halaman 2. Diuji: 3 halaman diminta, hanya 6 item muncul, karena sentinel yang sama sudah `revealed` dan tidak pernah diganti. Pola benar: **sentinel diganti** (`outerHTML`) oleh fragment yang membawa sentinel berikutnya. Diuji: semua halaman termuat (12 dari 12 item).

```html
{# templates/items/list.html #}
{% partialdef rows %}
{% for item in page %}<li>{{ item.name }}</li>{% endfor %}
{% if page.has_next %}
<li hx-get="{% url 'items:list' %}?page={{ page.next_page_number }}"
    hx-trigger="revealed"
    hx-swap="outerHTML"
    hx-indicator="this" class="htmx-indicator-host">Memuat...</li>
{% endif %}
{% endpartialdef %}

<ul id="item-list">{% partial rows %}</ul>
```

```python
@login_required
@vary_on_headers("HX-Request")
def item_list(request):
    qs = ItemSelector.get_list(user=request.user)       # urut tetap, mis. order_by("-created_at", "pk")
    page = Paginator(qs, per_page=20).get_page(request.GET.get("page"))
    template = "items/list.html#rows" if request.htmx else "items/list.html"
    return render(request, template, {"page": page})
```

Catatan: queryset harus punya urutan deterministik, jika tidak item bisa terduplikasi atau terlewat antar halaman. Gunakan `hx-trigger="intersect once"` bila sentinel perlu dipicu saat terlihat sebagian.

## 2. Modal `<dialog>` (tanpa `hx-on`)

`hx-on:*` butuh eval, jadi gagal di CSP ketat (diuji: tombol tidak bereaksi). Pakai `htmx-init.js` dari `setup.md` (listener `htmx:afterSwap` membuka dialog, event `closeModal` menutupnya). Diuji di bawah CSP `script-src 'self'; style-src 'self'`: dialog terbuka setelah swap dan tertutup setelah simpan.

```html
<button hx-get="{% url 'items:modal' %}" hx-target="#modal-content">Tambah Item</button>
```

```python
@login_required
def item_modal(request):
    return render(request, "items/modal.html#form", {"form": ItemForm()})

@login_required
@require_POST
def item_create_modal(request):
    form = ItemForm(request.POST)
    if not form.is_valid():
        return render(request, "items/modal.html#form", {"form": form}, status=422)  # tetap di modal
    ItemService.create(user=request.user, data=form.cleaned_data)
    response = HttpResponse(status=204)
    trigger_client_event(response, "closeModal")
    return trigger_client_event(response, "itemCreated", after="settle")
```

Form di modal: `hx-post=... hx-target="#modal-content" hx-swap="innerHTML"`. Setelah sukses, daftar di-refresh lewat event `itemCreated` (`hx-trigger="itemCreated from:body"` pada elemen daftar yang me-`hx-get` dirinya sendiri).

## 3. Validasi Real-time

```html
<input type="email" name="email"
       hx-post="{% url 'accounts:validate_email' %}" hx-trigger="blur changed"
       hx-target="next .field-msg" hx-swap="innerHTML">
<small class="field-msg"></small>
```

Peringatan: endpoint "email sudah terdaftar?" membocorkan daftar akun (enumerasi). Untuk form publik, batasi dengan rate limit (Nginx `limit_req` atau throttle) atau validasi hanya format; validasi unik cukup di submit. Untuk form di area login, boleh asal endpoint butuh login.

## 4. Response Header dari Server

```python
from django_htmx.http import (HttpResponseClientRedirect, HttpResponseClientRefresh,
                              HttpResponseLocation, retarget, reswap, reselect,
                              push_url, replace_url, trigger_client_event)

return HttpResponseClientRedirect("/dashboard/")     # HX-Redirect (full navigation)
return HttpResponseClientRefresh()                   # HX-Refresh
response = retarget(response, "#other")              # HX-Retarget
response = reswap(response, "beforeend")             # HX-Reswap
response = trigger_client_event(response, "itemCreated", {"id": str(item.pk)}, after="swap")
```

| Header | Fungsi |
|---|---|
| `HX-Redirect` | Navigasi penuh ke URL |
| `HX-Location` | Navigasi gaya boost tanpa reload |
| `HX-Refresh: true` | Muat ulang halaman |
| `HX-Retarget`, `HX-Reswap`, `HX-Reselect` | Ubah target, cara swap, atau bagian respons |
| `HX-Trigger`, `HX-Trigger-After-Swap`, `HX-Trigger-After-Settle` | Picu event di klien |
| `HX-Push-Url`, `HX-Replace-Url` | Atur riwayat |

Redirect biasa (302) dari view HTMX diikuti oleh XHR dan halaman tujuan akan di-swap ke target. Untuk navigasi gunakan `HX-Redirect`.

## 5. Loading State

```html
<button hx-post="{% url 'items:create' %}" hx-indicator="#spin" hx-disabled-elt="this">
  Simpan <span id="spin" class="htmx-indicator" aria-busy="true"></span>
</button>
```

CSS `.htmx-indicator` ada di `static/css/app.css` (lihat `setup.md`) karena `includeIndicatorStyles: false`.

## 6. CSRF

Standar proyek: `hx-headers` di `<body>` (lihat `base.html` di `setup.md`). Tidak perlu meta tag dan skrip tambahan, jadi aman di CSP tanpa nonce. `{% csrf_token %}` per form hanya untuk fallback tanpa JS.

Jika `CSRF_COOKIE_HTTPONLY = True` atau halaman di-cache penuh, token di `hx-headers` tetap benar selama halaman dirender per sesi. Jangan men-cache halaman yang memuat token untuk user berbeda.

## 7. Event

```javascript
// static/js/htmx-init.js — contoh listener tambahan
document.addEventListener("htmx:afterSwap", (e) => {
  // inisialisasi ulang widget pihak ketiga di e.detail.target
});
document.addEventListener("htmx:responseError", (e) => { /* lihat setup.md */ });
```

Event kustom dari server (`HX-Trigger`) diterima di `document`. `event.detail` berisi parameter dari server **dan** `elt` (elemen DOM), jadi `JSON.stringify(e.detail)` melempar error sirkular. Selalu destrukturisasi: `const { message, type } = e.detail`.

Memicu dari JS: `htmx.trigger("#el", "refresh")`.
