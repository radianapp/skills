# Object Storage: Setup Django

Backend apa pun yang kompatibel S3 (lihat `backend-dan-migrasi.md`). Kode di sini diuji dengan Django 6.1.3, django-storages 1.14.6, boto3 1.44.17 terhadap moto.

## 1. Dependensi dan env

```bash
uv add "django-storages[s3]" boto3
```

```bash
# .env.example  (nilai asli hanya di server / secret manager)
S3_ENDPOINT_URL=http://garage:3900
S3_PUBLIC_ENDPOINT_URL=https://files.example.com
S3_ACCESS_KEY=CHANGE_ME
S3_SECRET_KEY=CHANGE_ME
S3_REGION=garage
S3_ADDRESSING_STYLE=path
S3_MEDIA_BUCKET=app-media
```

`S3_PUBLIC_ENDPOINT_URL` boleh dikosongkan bila endpoint internal juga terjangkau browser (mis. pengembangan lokal).

## 2. Settings

```python
# settings/base.py
S3_OPTIONS = {
    "bucket_name": env("S3_MEDIA_BUCKET", default="app-media"),
    "endpoint_url": env("S3_ENDPOINT_URL"),
    "public_endpoint_url": env("S3_PUBLIC_ENDPOINT_URL", default=""),  # bukan opsi S3Storage
    "access_key": env("S3_ACCESS_KEY"),
    "secret_key": env("S3_SECRET_KEY"),
    "region_name": env("S3_REGION", default="us-east-1"),
    "addressing_style": env("S3_ADDRESSING_STYLE", default="path"),
}

STORAGES = {
    "default": {
        "BACKEND": "storages.backends.s3.S3Storage",
        "OPTIONS": {
            **{k: v for k, v in S3_OPTIONS.items() if k != "public_endpoint_url"},
            "signature_version": "s3v4",
            "default_acl": None,        # privat; akses lewat URL bertanda tangan
            "file_overwrite": False,    # nama bentrok diberi sufiks acak, bukan menimpa
            "querystring_auth": True,
            "querystring_expire": 300,
        },
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",  # static tetap di Nginx
    },
}
```

Catatan yang sudah diverifikasi:

- `public_endpoint_url` harus dikeluarkan dari `OPTIONS`: `S3Storage` menolak opsi yang tidak dikenalnya.
- `addressing_style="path"` aman untuk semua backend self-hosted; gaya virtual-hosted butuh DNS wildcard. Bila `region_name` salah di backend yang ketat soal region (Garage), tanda tangan ditolak.
- `file_overwrite=False` mengganti nama bentrok menjadi `nama_XXXXXXX.ext`; dengan key uuid, bentrok praktis tidak terjadi.
- `default_storage.url(name, expire=300, parameters={"ResponseContentDisposition": ...})` menghasilkan URL bertanda tangan dengan umur dan header unduh yang diminta, tetapi host-nya endpoint internal. Untuk browser pakai helper di `presigned-url.md`.

## 3. Bucket dan kunci

Pembuatan bucket dan kunci dilakukan operator, bukan kode aplikasi. Perintah per backend ada di `backend-dan-migrasi.md` (Garage) dan dokumentasi backend masing-masing. Satu bucket per fungsi (media, backup, snapshot, laporan), bukan satu bucket untuk semuanya dan bukan per pengguna; satu kunci aplikasi per bucket dengan izin baca/tulis saja.

## 4. Model dengan path aman

```python
# apps/files/models.py
from django.db import models, transaction
from django.db.models.signals import post_delete
from django.dispatch import receiver

from .storage import new_key


def document_path(instance, filename):
    # nama asli hanya dipakai untuk ekstensi yang diizinkan; sisanya acak
    return new_key(f"documents/{instance.organization_id}", filename)


class Document(models.Model):
    organization = models.ForeignKey("core.Organization", on_delete=models.CASCADE)
    file = models.FileField(upload_to=document_path, max_length=255)
    original_filename = models.CharField(max_length=255)  # tampilan dan nama unduhan
    content_type = models.CharField(max_length=100)
    size_bytes = models.PositiveIntegerField()


@receiver(post_delete, sender=Document)
def delete_file_after_commit(sender, instance, **kwargs):
    name, storage = instance.file.name, instance.file.storage
    if name:
        transaction.on_commit(lambda: storage.delete(name))
```

Alasan:

- `filename.split(".")[-1]` pada kode lama menerima ekstensi apa saja (`evil.php`, string kosong, 300 karakter). `safe_ext` hanya meloloskan `.pdf .jpg .jpeg .png` (huruf kecil) dan selain itu mengosongkan.
- `post_delete` dipanggil juga oleh `queryset.delete()` (diuji), sedangkan memanggil `file.delete()` manual mudah terlupa. `on_commit` memastikan file hanya dihapus bila transaksi berhasil.
- `FileField.max_length` bawaan 100; path `documents/<id>/<32 hex>.pdf` masih muat, tetapi 255 menghindari kejutan bila prefix bertambah.
- Penghapusan massal yang memakai `_raw_delete` atau SQL langsung melewati sinyal; jangan dipakai pada model berisi file.

## 5. Upload lewat service layer

```python
# apps/files/services.py
from django.core.exceptions import ValidationError

from .storage import ALLOWED_TYPES, MAGIC

MAX_SIZE_BYTES = 10 * 1024 * 1024


def sniff_content_type(uploaded) -> str | None:
    head = uploaded.read(16)
    uploaded.seek(0)
    for ctype, signatures in MAGIC.items():
        if any(head.startswith(sig) for sig in signatures):
            return ctype
    return None


def upload_document(organization, uploaded) -> "Document":
    if uploaded.size > MAX_SIZE_BYTES:
        raise ValidationError("Ukuran file melebihi 10 MB.")
    ctype = sniff_content_type(uploaded)  # jangan percaya uploaded.content_type dari klien
    if ctype not in ALLOWED_TYPES:
        raise ValidationError("Tipe file tidak diizinkan.")
    return Document.objects.create(
        organization=organization,
        file=uploaded,
        original_filename=uploaded.name[:255],
        content_type=ctype,
        size_bytes=uploaded.size,
    )
```

`uploaded.content_type` adalah klaim klien; byte awal file adalah buktinya. `sniff_content_type` hanya mengecek tanda tangan awal dan tidak menggantikan pemindaian antivirus bila diwajibkan.

```python
# apps/files/views.py: pola HTMX
@login_required
@require_POST
def document_upload(request):
    uploaded = request.FILES.get("file")
    if not uploaded:
        return render(request, "files/_upload_error.html", {"error": "File tidak ditemukan."}, status=422)
    try:
        document = upload_document(request.user.organization, uploaded)
    except ValidationError as exc:
        return render(request, "files/_upload_error.html", {"error": exc.messages[0]}, status=422)
    return render(request, "files/_document_item.html", {"document": document})
```

Status 422 agar HTMX 2 menukar konten error (lihat `stack-htmx`). Batas ukuran juga dipasang di Nginx (`client_max_body_size`); Django menghitung `DATA_UPLOAD_MAX_MEMORY_SIZE` tanpa file unggahan, jadi batas itu bukan pelindung untuk file.

## 6. View unduh

```python
@login_required
def document_download(request, pk):
    document = get_object_or_404(Document, pk=pk, organization=request.user.organization)
    return redirect(presigned_download(document.file.name, document.original_filename, expires=300))
```

Jangan simpan atau log URL hasilnya: query string memuat tanda tangan. Hasil redirect tidak boleh di-cache publik.
