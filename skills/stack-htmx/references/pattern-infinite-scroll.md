# HTMX: Pattern: Infinite Scroll

## 8. Pattern: Infinite Scroll

```html
<!-- templates/items/list.html -->
<ul id="item-list">
  {% for item in items %}
    {% include "items/_item.html" %}
  {% endfor %}
</ul>

{% if page.has_next %}
<div hx-get="{% url 'items:list' %}?page={{ page.next_page_number }}"
     hx-trigger="revealed"
     hx-target="#item-list"
     hx-swap="beforeend"
     hx-indicator="#load-more-spinner">
  <span id="load-more-spinner" class="htmx-indicator">Memuat...</span>
</div>
{% endif %}
```

```python
# views.py
def item_list(request):
    qs = ItemSelector.get_list(user=request.user)
    paginator = Paginator(qs, per_page=20)
    page = paginator.get_page(request.GET.get("page", 1))

    if request.htmx:
        # Kembalikan hanya fragment items (tanpa layout)
        return render(request, "items/_items_fragment.html", {"items": page})
    return render(request, "items/list.html", {"items": page, "page": page})
```

---

## 9. Pattern: Modal Dialog

```html
<!-- base.html — tambahkan container modal -->
<dialog id="modal" hx-on::htmx:after-request="if(event.detail.successful) this.close()">
  <article id="modal-content">
    <!-- Diisi oleh HTMX -->
  </article>
</dialog>
```

```html
<!-- Trigger modal dari mana saja -->
<button hx-get="{% url 'items:create_modal' %}"
        hx-target="#modal-content"
        hx-on::after-request="document.getElementById('modal').showModal()">
  Tambah Item
</button>
```

```python
# views.py
def item_create_modal(request):
    """Kembalikan form untuk ditampilkan di modal."""
    form = ItemForm()
    return render(request, "items/_modal_form.html", {"form": form})
```

```html
<!-- templates/items/_modal_form.html -->
<form hx-post="{% url 'items:create' %}"
      hx-target="#item-list"
      hx-swap="afterbegin"
      hx-on::after-request="if(event.detail.successful) document.getElementById('modal').close()">
  {% csrf_token %}
  <header><h3>Tambah Item</h3></header>
  {{ form.as_p }}
  <footer>
    <button type="button" onclick="document.getElementById('modal').close()">Batal</button>
    <button type="submit">Simpan</button>
  </footer>
</form>
```

---

## 10. Pattern: Form Validation Real-time

```html
<form hx-post="{% url 'register' %}" hx-target="this" hx-swap="outerHTML">
  {% csrf_token %}

  <div>
    <input type="email"
           name="email"
           hx-post="{% url 'validate_email' %}"
           hx-trigger="blur"
           hx-target="next .error-msg"
           hx-swap="innerHTML">
    <small class="error-msg"></small>
  </div>

  <button type="submit">Daftar</button>
</form>
```

```python
# views.py
@require_POST
def validate_email(request):
    email = request.POST.get("email", "")
    if User.objects.filter(email=email).exists():
        return HttpResponse('<span style="color:red">Email sudah terdaftar.</span>')
    return HttpResponse('<span style="color:green">Email tersedia.</span>')
```

---

## 11. Response Headers — Server Control

Server bisa mengontrol HTMX client via response headers:

```python
from django_htmx.http import (
    HttpResponseClientRedirect,
    HttpResponseClientRefresh,
    retarget,
    reswap,
    trigger_client_event,
)

# Redirect client ke URL lain (tanpa full page reload)
def some_view(request):
    return HttpResponseClientRedirect("/dashboard/")

# Refresh halaman saat ini
def another_view(request):
    return HttpResponseClientRefresh()

# Override target dan swap strategy dari server
def flexible_view(request):
    response = render(request, "fragment.html", context)
    retarget(response, "#other-target")
    reswap(response, "beforeend")
    return response

# Trigger event di client setelah response
def event_view(request):
    response = render(request, "fragment.html", context)
    trigger_client_event(response, "itemCreated", {"id": str(item.pk)})
    return response
```

### HX-Response-Headers Umum

| Header | Fungsi |
|--------|--------|
| `HX-Redirect` | Redirect ke URL |
| `HX-Refresh: true` | Refresh halaman |
| `HX-Retarget` | Override `hx-target` |
| `HX-Reswap` | Override `hx-swap` |
| `HX-Trigger` | Trigger event di client |
| `HX-Trigger-After-Swap` | Trigger event setelah swap |
| `HX-Push-Url` | Push URL ke history |

---

## 12. Loading States

```html
<!-- CSS untuk loading indicator bawaan HTMX -->
<style>
  .htmx-indicator { display: none; }
  .htmx-request .htmx-indicator { display: inline; }
  .htmx-request.htmx-indicator { display: inline; }
</style>

<!-- Spinner sederhana dengan PicoCSS -->
<button hx-post="/action" hx-indicator="#spinner">
  <span>Simpan</span>
  <span id="spinner" class="htmx-indicator" aria-busy="true"></span>
</button>

<!-- Disable button saat loading -->
<button hx-post="/action"
        hx-disabled-elt="this">
  Kirim
</button>
```

---

## 13. CSRF di HTMX

Django CSRF wajib disertakan. Ada dua cara:

### Cara 1: Meta tag (Recommended)

```html
<!-- base.html — dalam <head> -->
<meta name="csrf-token" content="{{ csrf_token }}">

<script>
  // Otomatis kirim CSRF di semua HTMX request
  document.addEventListener("htmx:configRequest", (e) => {
    e.detail.headers["X-CSRFToken"] =
      document.querySelector("meta[name=csrf-token]").content;
  });
</script>
```

### Cara 2: `{% csrf_token %}` di setiap form

```html
<form hx-post="/submit">
  {% csrf_token %}
  ...
</form>
```

> **Penting:** Cara 1 lebih praktis untuk non-form HTMX request (DELETE, PATCH, PUT).

---

## 14. Event System

### Listen ke HTMX Events

```javascript
// Event lifecycle HTMX
document.addEventListener("htmx:beforeRequest", (e) => {
  console.log("Request dimulai:", e.detail.requestConfig.path);
});

document.addEventListener("htmx:afterSwap", (e) => {
  // Re-initialize komponen JS setelah swap (misal: third-party widget)
  initTooltips();
});

document.addEventListener("htmx:responseError", (e) => {
  console.error("Error:", e.detail.xhr.status);
});

// Listen custom event dari server (HX-Trigger)
document.addEventListener("itemCreated", (e) => {
  showNotification("Item berhasil dibuat!");
});
```

### Trigger Event dari JS

```javascript
// Trigger HTMX request dari JS
htmx.trigger("#my-element", "customEvent");

// Atau via DOM event
document.getElementById("my-element").dispatchEvent(new Event("refresh"));
```

---

