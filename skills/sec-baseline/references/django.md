# Contoh Django

## Kepemilikan data (cegah IDOR)
```python
@login_required
def document_detail(request, pk: int):
    document = get_object_or_404(Document, pk=pk, owner=request.user)
    return render(request, "documents/detail.html", {"document": document})
```
Untuk banyak view, gunakan manager/queryset `for_user(user)` agar filter tidak terlupa.

## Enkripsi kolom sensitif
```python
from cryptography.fernet import Fernet
from django.conf import settings

fernet = Fernet(settings.FIELD_ENCRYPTION_KEY)  # dari env, bukan hardcode

def encrypt(value: str) -> str:
    return fernet.encrypt(value.encode()).decode()

def decrypt(token: str) -> str:
    return fernet.decrypt(token.encode()).decode()
```
Simpan rotasi kunci dalam rencana; kolom terenkripsi tidak bisa dicari langsung.

## Audit log
```python
class AuditLog(models.Model):
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    action = models.CharField(max_length=64)          # mis. "document.export"
    target = models.CharField(max_length=128)         # mis. "document:42"
    ip_address = models.GenericIPAddressField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)

def audit(request, action: str, target: str) -> None:
    AuditLog.objects.create(actor=request.user, action=action, target=target,
                            ip_address=request.META.get("REMOTE_ADDR"))
```

## HTMX + CSRF
```html
<body hx-headers='{"X-CSRFToken": "{{ csrf_token }}"}'>
```

## Escape output
Template Django meng-escape otomatis; hindari `|safe` dan `mark_safe` untuk input pengguna.
Markdown dari pengguna: render lalu sanitasi (mis. `nh3.clean(html, tags=ALLOWED_TAGS)`).
