# HTMX: Toast, Out-of-Band Swap, Polling, Anti-Pattern

## 1. Toast lewat HX-Trigger

Diuji: event diterima di `document`, JSON non-ASCII ("Selesai é") sampai utuh (`trigger_client_event` meng-escape ke `é`), dan berfungsi untuk respons 200 maupun 204.

```python
from django_htmx.http import trigger_client_event

@login_required
@require_http_methods(["DELETE"])
def item_delete(request, pk):
    get_object_or_404(Item, pk=pk, owner=request.user).delete()
    return trigger_client_event(HttpResponse(""), "showToast",
                                {"message": "Item berhasil dihapus.", "type": "success"})
```

```javascript
// static/js/htmx-init.js
document.addEventListener("showToast", (e) => {
  const { message, type } = e.detail;          // jangan JSON.stringify(e.detail): ada elt (DOM)
  const toast = document.createElement("div");
  toast.className = `toast toast-${type}`;
  toast.textContent = message;                 // textContent, bukan innerHTML
  document.getElementById("toast-container").appendChild(toast);
  setTimeout(() => toast.remove(), 4000);
});
```

Untuk pesan setelah navigasi penuh (redirect) gunakan `django.contrib.messages` dan render di base template; jangan mengandalkan `HX-Trigger` pada respons redirect.

## 2. Out-of-Band Swap

Diuji: elemen utama masuk ke target, `<span hx-swap-oob="true">` mengganti elemen berid sama di tempat lain.

```html
{# templates/items/list.html #}
{% partialdef item_oob %}
<li id="item-{{ item.pk }}">{{ item.name }}</li>
<span id="item-count" hx-swap-oob="true">{{ total_count }}</span>
{% endpartialdef %}
```

```python
return render(request, "items/list.html#item_oob",
              {"item": item, "total_count": Item.objects.filter(owner=request.user).count()})
```

Aturan:

- Elemen OOB harus punya `id` yang ada di halaman. Jika tidak ada, HTMX hanya mencatat `htmx:oobErrorNoTarget` di console dan tidak menampilkan apa pun (terlihat saat diuji).
- Bentuk lain: `hx-swap-oob="innerHTML:#item-count"` atau `beforeend:#list`.
- Untuk baris tabel di dalam OOB, bungkus dengan `<template>` agar parser HTML tidak membuang `<tr>`.

## 3. Polling

```html
<div hx-get="{% url 'jobs:status' job.pk %}" hx-trigger="every 10s" hx-swap="outerHTML">...</div>
```

Hentikan polling dari server saat selesai:

```python
from django_htmx.http import HttpResponseStopPolling

def job_status(request, pk):
    job = get_object_or_404(Job, pk=pk, owner=request.user)   # status job milik user, bukan AsyncResult langsung
    if job.is_finished:
        return HttpResponseStopPolling()                       # HTTP 286
    return render(request, "jobs/status.html#progress", {"job": job})
```

Minimal 10 detik antar poll untuk data yang tidak real-time. Pakai SSE atau WebSocket jika butuh di bawah 5 detik.

## 4. Anti-Pattern

| Jangan | Karena | Gunakan |
|---|---|---|
| Mengembalikan `JsonResponse` ke elemen `hx-*` | HTMX menukar HTML | Render partial |
| Mengandalkan 422 tanpa `responseHandling` | Fragment error tidak pernah tampil | Entri `422` di `htmx-config` |
| `hx-patch` dengan `request.POST` | `request.POST` kosong | `hx-post`, atau `QueryDict(request.body)` |
| `@login_required` untuk endpoint fragment | Halaman login masuk ke target | `htmx_login_required` |
| `hx-on:*`, `onclick=`, `<script>` inline di CSP ketat | Diblokir diam-diam | Listener di `htmx-init.js` |
| Sentinel infinite scroll tanpa penggantian | Hanya halaman 2 termuat | `hx-swap="outerHTML"` dan sentinel baru |
| `JSON.stringify(e.detail)` | `detail.elt` sirkular | Destrukturisasi |
| Filter kepemilikan hanya di template | Data bocor lewat URL fragment | Filter di selector dan view |
| Menyisipkan HTML user mentah ke halaman HTMX | Atribut `hx-*` di konten user aktif | Auto-escape Django dan `hx-disable` |
| Polling 1 detik | Beban server | `every 10s` atau SSE |
| `<script src="...htmx.org@2">` tanpa versi | Update diam-diam, tanpa SRI | Self-host, atau versi dan SRI |
