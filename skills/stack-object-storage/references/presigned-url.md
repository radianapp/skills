# Presigned URL: Unduh dan Upload Langsung

Diuji terhadap moto: GET dengan `ResponseContentDisposition`, POST, `finalize_upload` (tipe, ukuran, byte awal, awalan tenant, objek belum ada), penandatanganan offline dengan endpoint berbeda. **Tidak diuji**: penegakan syarat POST oleh backend sungguhan, `Host` lewat reverse proxy.

## 1. Dua klien, dua tujuan

- `internal_client()`: dipakai server Django (`head_object`, `get_object`, `delete_object`) lewat `S3_ENDPOINT_URL`.
- `public_client()`: hanya **menandatangani** URL/POST untuk browser memakai `S3_PUBLIC_ENDPOINT_URL`. Penandatanganan tidak membuka koneksi; hostnya ikut masuk tanda tangan (diuji: URL keluar dengan `files.example.com`).

Bila Nginx mem-proxy `files.example.com` ke storage, teruskan `Host` asli (`proxy_set_header Host $http_host;`) dan jangan menulis ulang path; selain itu tanda tangan tidak cocok.

## 2. Helper

```python
# apps/files/storage.py
import posixpath
import uuid
from functools import lru_cache

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError
from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils.http import content_disposition_header

# content type yang diizinkan -> ekstensi. Satu-satunya sumber kebenaran.
ALLOWED_TYPES = {
    "application/pdf": ".pdf",
    "image/jpeg": ".jpg",
    "image/png": ".png",
}
MAGIC = {
    "application/pdf": (b"%PDF-",),
    "image/jpeg": (b"\xff\xd8\xff",),
    "image/png": (b"\x89PNG\r\n\x1a\n",),
}


def safe_ext(filename: str | None) -> str:
    """Ekstensi dari nama asli, hanya bila ada di daftar izin; selain itu kosong."""
    ext = posixpath.splitext(filename or "")[1].lower()
    return ext if ext in set(ALLOWED_TYPES.values()) | {".jpeg"} else ""


def new_key(prefix: str, filename: str | None = None, ext: str = "") -> str:
    """Nama objek acak. Nama asli TIDAK ikut ke key."""
    return f"{prefix.strip('/')}/{uuid.uuid4().hex}{ext or safe_ext(filename)}"


def _client(endpoint_url: str):
    o = settings.S3_OPTIONS
    return boto3.client(
        "s3",
        endpoint_url=endpoint_url,
        aws_access_key_id=o["access_key"],
        aws_secret_access_key=o["secret_key"],
        region_name=o["region_name"],
        config=Config(signature_version="s3v4", s3={"addressing_style": o["addressing_style"]}),
    )


@lru_cache(maxsize=1)
def public_client():
    o = settings.S3_OPTIONS
    return _client(o.get("public_endpoint_url") or o["endpoint_url"])


@lru_cache(maxsize=1)
def internal_client():
    return _client(settings.S3_OPTIONS["endpoint_url"])


def presigned_download(key: str, filename: str, expires: int = 300, bucket: str | None = None) -> str:
    return public_client().generate_presigned_url(
        "get_object",
        Params={
            "Bucket": bucket or settings.S3_OPTIONS["bucket_name"],
            "Key": key,
            "ResponseContentDisposition": content_disposition_header(True, filename),
        },
        ExpiresIn=expires,
    )


def presigned_upload(prefix: str, content_type: str, max_bytes: int, expires: int = 300) -> dict:
    """Presigned POST. Key dibuat server; klien hanya boleh mengirim file."""
    if content_type not in ALLOWED_TYPES:
        raise ValidationError("Tipe file tidak diizinkan.")
    key = new_key(prefix, ext=ALLOWED_TYPES[content_type])
    post = public_client().generate_presigned_post(
        settings.S3_OPTIONS["bucket_name"],
        key,
        Fields={"Content-Type": content_type},
        Conditions=[{"Content-Type": content_type}, ["content-length-range", 1, max_bytes]],
        ExpiresIn=expires,
    )
    return {"url": post["url"], "fields": post["fields"], "key": key}


def finalize_upload(key: str, prefix: str, max_bytes: int) -> dict:
    """Wajib dipanggil sebelum menyimpan key ke database setelah upload langsung.

    Tidak boleh percaya backend menegakkan `content-length-range`: cek sendiri.
    """
    if not key.startswith(prefix.rstrip("/") + "/") or ".." in key:
        raise ValidationError("Key bukan milik Anda.")
    bucket = settings.S3_OPTIONS["bucket_name"]
    c = internal_client()
    try:
        head = c.head_object(Bucket=bucket, Key=key)
    except ClientError as exc:
        if exc.response["Error"]["Code"] in {"404", "NoSuchKey", "NotFound"}:
            raise ValidationError("Objek belum diunggah.") from exc
        raise
    ctype, size = head["ContentType"], head["ContentLength"]
    problem = None
    if ctype not in ALLOWED_TYPES:
        problem = "Tipe file tidak diizinkan."
    elif size > max_bytes:
        problem = "Ukuran file melebihi batas."
    else:
        first = c.get_object(Bucket=bucket, Key=key, Range="bytes=0-15")["Body"].read()
        if not any(first.startswith(m) for m in MAGIC[ctype]):
            problem = "Isi file tidak sesuai tipenya."
    if problem:
        c.delete_object(Bucket=bucket, Key=key)
        raise ValidationError(problem)
    return {"content_type": ctype, "size": size}
```

## 3. View upload langsung

```python
@login_required
@require_POST
def upload_ticket(request):
    ctype = request.POST.get("content_type", "")
    try:
        ticket = presigned_upload(
            f"documents/{request.user.organization_id}", ctype, MAX_SIZE_BYTES, expires=300
        )
    except ValidationError as exc:
        return JsonResponse({"error": exc.messages[0]}, status=422)
    return JsonResponse(ticket)


@login_required
@require_POST
def upload_finalize(request):
    key = request.POST.get("key", "")
    prefix = f"documents/{request.user.organization_id}"
    try:
        info = finalize_upload(key, prefix, MAX_SIZE_BYTES)
    except ValidationError as exc:
        return JsonResponse({"error": exc.messages[0]}, status=422)
    doc = Document.objects.create(
        organization=request.user.organization,
        file=key,                                   # nama objek yang sudah ada di bucket
        original_filename=request.POST.get("filename", "")[:255],
        content_type=info["content_type"],
        size_bytes=info["size"],
    )
    return JsonResponse({"id": doc.pk})
```

`file=key` menautkan objek yang sudah ada tanpa mengunggah ulang. Awalan tenant pada `finalize_upload` mencegah pengguna mendaftarkan key milik tenant lain.

## 4. Browser

CSP proyek yang ketat: simpan skrip ini sebagai berkas statis (bukan inline) dan ambil token CSRF dari `hx-headers` atau cookie sesuai konvensi proyek.

```javascript
// static/js/direct-upload.js
async function directUpload(file, csrf) {
  const ticketRes = await fetch("/files/upload-ticket/", {
    method: "POST",
    headers: { "X-CSRFToken": csrf },
    body: new URLSearchParams({ content_type: file.type }),
  });
  if (!ticketRes.ok) throw new Error((await ticketRes.json()).error);
  const { url, fields, key } = await ticketRes.json();

  const form = new FormData();
  Object.entries(fields).forEach(([k, v]) => form.append(k, v));
  form.append("file", file); // field `file` harus yang TERAKHIR
  const up = await fetch(url, { method: "POST", body: form });
  if (!up.ok) throw new Error("Unggah ke storage gagal");

  const fin = await fetch("/files/upload-finalize/", {
    method: "POST",
    headers: { "X-CSRFToken": csrf },
    body: new URLSearchParams({ key, filename: file.name }),
  });
  if (!fin.ok) throw new Error((await fin.json()).error);
  return fin.json();
}
```

CORS: bucket harus mengizinkan `POST` dari origin aplikasi. Pengaturan CORS bucket berbeda tiap backend dan tidak diuji di sini.

## 5. Praktik

- Umur URL 300 detik; tulis alasannya bila lebih panjang.
- HTTPS saja; jangan log URL penuh (redaksi query string).
- Presigned **PUT** hanya untuk klien tepercaya non-browser (mis. perangkat edge), dengan `ContentType` yang ditandatangani, key dibuat server, umur ≤ 120 detik, dan tetap `finalize_upload`. Catatan: moto menerima PUT dengan `Content-Type` yang berbeda dari yang ditandatangani; backend sungguhan seharusnya menolaknya, tetapi jangan bergantung pada itu.
- Satu kali pakai bukan fitur S3; bila diperlukan, catat penggunaan di level aplikasi.
