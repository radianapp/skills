# HTMX: Pola Notifikasi / Toast

## 15. Pola Notifikasi / Toast

```python
# views.py — Kirim notifikasi via HX-Trigger
import json
from django.http import HttpResponse

def item_delete(request, pk):
    item = get_object_or_404(Item, pk=pk, owner=request.user)
    item.delete()
    response = HttpResponse("")
    response["HX-Trigger"] = json.dumps({
        "showToast": {"message": "Item berhasil dihapus.", "type": "success"}
    })
    return response
```

```html
<!-- base.html -->
<div id="toast-container" aria-live="polite"></div>

<script>
  document.addEventListener("showToast", (e) => {
    const { message, type } = e.detail;
    const toast = document.createElement("div");
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    document.getElementById("toast-container").appendChild(toast);
    setTimeout(() => toast.remove(), 3000);
  });
</script>
```

---

## 16. Out-of-Band Swaps (OOB)

Update beberapa bagian halaman sekaligus dari satu response:

```python
# views.py
def item_create(request):
    item = ItemService.create(...)
    # Response utama: item baru
    # OOB: update counter di navbar
    return render(request, "items/_item_with_oob.html", {
        "item": item,
        "total_count": Item.objects.filter(owner=request.user).count(),
    })
```

```html
<!-- templates/items/_item_with_oob.html -->

<!-- Fragment utama (masuk ke hx-target) -->
<li id="item-{{ item.pk }}">{{ item.name }}</li>

<!-- OOB: update elemen lain di luar hx-target -->
<span hx-swap-oob="innerHTML:#item-count">{{ total_count }}</span>
```

---

## 18. Anti-Pattern — Hindari Ini

```html
<!-- ❌ Jangan return JSON dari HTMX endpoint -->
<!-- HTMX butuh HTML, bukan JSON -->
def bad_view(request):
    return JsonResponse({"status": "ok"})  # ❌

<!-- ❌ Jangan manipulasi DOM besar-besaran via JS setelah swap -->
<!-- Lebih baik render ulang dari server -->

<!-- ❌ Jangan buat state di JS yang harus sync dengan server -->
<!-- Gunakan server sebagai single source of truth -->

<!-- ❌ Jangan lupa status 422 untuk form error -->
return render(request, "form.html", {"form": form})  # ❌ status 200
return render(request, "form.html", {"form": form}, status=422)  # ✅

<!-- ❌ Jangan polling terlalu agresif -->
<div hx-get="/status" hx-trigger="every 1s">  <!-- ❌ terlalu cepat -->
<div hx-get="/status" hx-trigger="every 10s"> <!-- ✅ -->
```

---

*Skill ini dirancang untuk stack: Django 5 + HTMX 2.x + PicoCSS + django-htmx. Lihat skill `stack-django` untuk pola integrasi service layer dan view.*
