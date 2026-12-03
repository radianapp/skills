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
Rotasi kunci: `MultiFernet([kunci_baru, kunci_lama])` mendekripsi dengan kunci mana pun dan
mengenkripsi dengan kunci pertama; jalankan `rotate()` bertahap. Kolom terenkripsi tidak bisa
dicari langsung; simpan hash terpisah (HMAC) bila perlu pencarian kesamaan.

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
Di belakang reverse proxy, `REMOTE_ADDR` berisi IP proxy. Ambil IP klien dari header yang
diset proxy tepercaya saja (mis. `X-Forwarded-For` paling kanan yang ditambahkan proxy
sendiri), jangan percaya header yang dikirim klien.

## Download file aman (cegah IDOR dan path traversal)
```python
@login_required
def document_download(request, pk: int):
    document = get_object_or_404(Document, pk=pk, owner=request.user)
    audit(request, "document.download", f"document:{document.pk}")
    return FileResponse(document.file.open("rb"), as_attachment=True, filename=document.original_name)
```
Path file berasal dari record yang sudah dicek, bukan dari parameter request.

## Verifikasi webhook
```python
import hashlib, hmac, time

def verify_webhook(body: bytes, signature: str, timestamp: str) -> bool:
    if abs(time.time() - int(timestamp)) > 300:          # tolak replay lama
        return False
    expected = hmac.new(settings.WEBHOOK_SECRET.encode(), f"{timestamp}.".encode() + body,
                        hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)       # constant-time
```
Gagal verifikasi = 401/403 (fail-closed). Proses event secara idempoten (simpan ID event).
Format tanda tangan mengikuti dokumentasi penyedia.

## Ambil URL dari pengguna (cegah SSRF)
```python
import ipaddress, socket
from urllib.parse import urlparse

ALLOWED_HOSTS = {"images.example.com"}

def safe_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS:
        raise ValueError("URL tidak diizinkan")
    for info in socket.getaddrinfo(parsed.hostname, 443):
        ip = ipaddress.ip_address(info[4][0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
            raise ValueError("Alamat internal diblok")
    return url
# requests.get(safe_url(url), timeout=5, allow_redirects=False, stream=True)
```

## HTMX + CSRF
```html
<body hx-headers='{"X-CSRFToken": "{{ csrf_token }}"}'>
```

## Escape output
Template Django meng-escape otomatis; hindari `|safe` dan `mark_safe` untuk input pengguna.
Markdown dari pengguna: render lalu sanitasi (mis. `nh3.clean(html, tags=ALLOWED_TAGS)`).
