# MinIO: Setup

## 2. Setup

```bash
uv add django-storages[s3] boto3
```

```bash
# Install MinIO Server (jika belum ada — biasanya sudah via Docker Compose)
docker run -d --name minio \
  -p 9000:9000 -p 9001:9001 \
  -e "MINIO_ROOT_USER=admin" \
  -e "MINIO_ROOT_PASSWORD=supersecretpassword" \
  -v /data/minio:/data \
  minio/minio server /data --console-address ":9001"

# MinIO Client (mc) — untuk operasi CLI
curl https://dl.min.io/client/mc/release/linux-amd64/mc -o /usr/local/bin/mc
chmod +x /usr/local/bin/mc
mc alias set myminio http://localhost:9000 admin supersecretpassword
```

### Buat Bucket per Fungsi

```bash
mc mb myminio/app-media           # User uploads (avatar, dokumen)
mc mb myminio/app-static          # Static assets (jika tidak pakai CDN)
mc mb myminio/app-backups         # Database backup
mc mb myminio/vigilink-snapshots  # CCTV snapshot images
mc mb myminio/semop-reports       # Generated PDF/Excel reports

# Set policy default: PRIVATE (tidak ada akses publik)
mc anonymous set none myminio/app-media
mc anonymous set none myminio/vigilink-snapshots
```

---

## 3. Django Settings — STORAGES (Django 4.2+)

```python
# settings/base.py
STORAGES = {
    "default": {
        "BACKEND": "storages.backends.s3.S3Storage",
        "OPTIONS": {
            "bucket_name": env("MINIO_MEDIA_BUCKET", default="app-media"),
            "endpoint_url": env("MINIO_ENDPOINT", default="http://localhost:9000"),
            "access_key": env("MINIO_ACCESS_KEY"),
            "secret_key": env("MINIO_SECRET_KEY"),
            "region_name": "us-east-1",       # MinIO tidak strict soal region, tapi wajib diisi
            "addressing_style": "path",        # WAJIB untuk MinIO (bukan virtual-hosted)
            "signature_version": "s3v4",
            "default_acl": None,               # private — akses via presigned URL
            "file_overwrite": False,           # jangan timpa file dengan nama sama
            "querystring_auth": True,           # generate signed URL otomatis
            "querystring_expire": 3600,         # default expiry presigned URL: 1 jam
        },
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
        # Static files tetap di Nginx/local — lebih simpel dan cepat
        # MinIO untuk static hanya jika butuh CDN terpisah
    },
}

AWS_S3_ENDPOINT_URL = env("MINIO_ENDPOINT")  # untuk kompatibilitas kode lama yang masih cek AWS_*
```

```bash
# .env
MINIO_ENDPOINT=http://minio.internal:9000
MINIO_ACCESS_KEY=app-app-access-key
MINIO_SECRET_KEY=app-app-secret-key-jangan-commit
MINIO_MEDIA_BUCKET=app-media
```

> **Penting:** `addressing_style: "path"` WAJIB untuk MinIO self-hosted. Jika pakai `"virtual"` (default S3 AWS), request akan gagal karena MinIO tidak resolve subdomain bucket secara otomatis tanpa konfigurasi DNS tambahan.

---

## 4. Model dengan File Storage

```python
# models.py
import uuid
from django.db import models

def avatar_upload_path(instance, filename):
    """Random nama file — cegah enumeration/brute-force path."""
    ext = filename.split(".")[-1]
    random_name = uuid.uuid4().hex
    return f"avatars/{instance.user_id}/{random_name}.{ext}"

class UserProfile(models.Model):
    user = models.OneToOneField("accounts.User", on_delete=models.CASCADE)
    avatar = models.ImageField(upload_to=avatar_upload_path, blank=True, null=True)

def document_upload_path(instance, filename):
    ext = filename.split(".")[-1]
    return f"documents/{instance.organization_id}/{uuid.uuid4().hex}.{ext}"

class Document(models.Model):
    organization = models.ForeignKey("core.Organization", on_delete=models.CASCADE)
    file = models.FileField(upload_to=document_upload_path)
    original_filename = models.CharField(max_length=255)  # simpan nama asli terpisah
    content_type = models.CharField(max_length=100)
    size_bytes = models.PositiveIntegerField()
```

> **Kenapa random filename:** Mencegah directory brute-force di bucket publik dan menghindari collision saat banyak user upload file dengan nama sama (`photo.jpg`).

---

## 5. Upload File — Pattern Service Layer

```python
# services.py
from django.core.files.uploadedfile import UploadedFile

class DocumentService:
    ALLOWED_CONTENT_TYPES = {"application/pdf", "image/jpeg", "image/png"}
    MAX_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB

    @classmethod
    def upload(cls, organization, uploaded_file: UploadedFile) -> "Document":
        if uploaded_file.content_type not in cls.ALLOWED_CONTENT_TYPES:
            raise ValueError(f"Tipe file tidak diizinkan: {uploaded_file.content_type}")
        if uploaded_file.size > cls.MAX_SIZE_BYTES:
            raise ValueError("Ukuran file melebihi 10 MB")

        document = Document.objects.create(
            organization=organization,
            file=uploaded_file,
            original_filename=uploaded_file.name,
            content_type=uploaded_file.content_type,
            size_bytes=uploaded_file.size,
        )
        return document
```

```python
# views.py — HTMX upload pattern
@login_required
@require_POST
def document_upload(request):
    uploaded_file = request.FILES.get("file")
    if not uploaded_file:
        return HttpResponse("File tidak ditemukan", status=422)
    try:
        document = DocumentService.upload(
            organization=request.user.organization,
            uploaded_file=uploaded_file,
        )
    except ValueError as e:
        return render(request, "documents/_upload_error.html", {"error": str(e)}, status=422)
    return render(request, "documents/_document_item.html", {"document": document})
```

---

## 6. Presigned URL — Akses Temporer ke File Privat

### Generate Presigned URL untuk Download

```python
# services.py
import boto3
from django.conf import settings
from datetime import timedelta

def get_presigned_download_url(file_field, expires_in: int = 3600) -> str:
    """
    Generate presigned URL untuk akses file privat.
    expires_in dalam detik — default 1 jam.
    """
    client = boto3.client(
        "s3",
        endpoint_url=settings.STORAGES["default"]["OPTIONS"]["endpoint_url"],
        aws_access_key_id=settings.STORAGES["default"]["OPTIONS"]["access_key"],
        aws_secret_access_key=settings.STORAGES["default"]["OPTIONS"]["secret_key"],
    )
    return client.generate_presigned_url(
        "get_object",
        Params={
            "Bucket": file_field.storage.bucket_name,
            "Key": file_field.name,
        },
        ExpiresIn=expires_in,
    )
```

```python
# views.py — Endpoint download dengan expiry singkat
@login_required
def document_download(request, pk):
    document = get_object_or_404(Document, pk=pk, organization=request.user.organization)
    url = get_presigned_download_url(document.file, expires_in=300)  # 5 menit cukup untuk redirect
    return redirect(url)
```

### Generate Presigned URL untuk Upload Langsung dari Browser

Untuk file besar (video, snapshot batch), lebih efisien browser upload langsung ke MinIO tanpa lewat Django server:

```python
# views.py
@login_required
@require_POST
def get_upload_presigned_url(request):
    """Browser akan PUT file langsung ke MinIO menggunakan URL ini."""
    filename = request.POST.get("filename")
    content_type = request.POST.get("content_type")

    object_key = f"uploads/{request.user.id}/{uuid.uuid4().hex}_{filename}"

    client = boto3.client("s3", endpoint_url=settings.MINIO_ENDPOINT, ...)
    presigned_url = client.generate_presigned_url(
        "put_object",
        Params={
            "Bucket": "app-media",
            "Key": object_key,
            "ContentType": content_type,
        },
        ExpiresIn=600,  # 10 menit untuk selesai upload
    )
    return JsonResponse({"upload_url": presigned_url, "object_key": object_key})
```

```javascript
// Frontend: upload langsung ke MinIO via presigned URL
async function uploadFile(file) {
  const res = await fetch("/api/get-upload-url/", {
    method: "POST",
    headers: { "X-CSRFToken": getCsrfToken() },
    body: new URLSearchParams({ filename: file.name, content_type: file.type }),
  });
  const { upload_url, object_key } = await res.json();

  await fetch(upload_url, {
    method: "PUT",
    headers: { "Content-Type": file.type },
    body: file,
  });

  // Setelah selesai, beri tahu Django untuk simpan record di database
  return object_key;
}
```

### Best Practice Presigned URL

- **Expiry seminimal mungkin** — gunakan waktu sependek yang masuk akal untuk use case (5 menit untuk redirect download, 10 menit untuk upload form)
- **HTTPS only** — jangan transmit presigned URL lewat HTTP biasa
- **Jangan log presigned URL penuh** — querystring mengandung signature; redact di log aplikasi
- **Single-use tracking (opsional)** — untuk data sangat sensitif, track URL yang sudah dipakai di level aplikasi agar tidak reusable

---

