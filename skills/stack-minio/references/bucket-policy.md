# MinIO: Bucket Policy

## 7. Bucket Policy

### Private Bucket (Default — Rekomendasi Utama)

```bash
mc anonymous set none myminio/app-media
```

### Public Read-Only (Hanya untuk Asset Non-Sensitif)

```bash
# Hanya jika benar-benar perlu — misal logo publik, ilustrasi marketing
mc anonymous set download myminio/app-public-assets
```

### Policy JSON — Akses Granular per Access Key

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:PutObject", "s3:DeleteObject", "s3:ListBucket"],
      "Resource": [
        "arn:aws:s3:::app-media/*",
        "arn:aws:s3:::app-media"
      ]
    }
  ]
}
```

```bash
mc admin policy create myminio app-app-policy ./policy.json
mc admin policy attach myminio app-app-policy --user app-app-user
```

> **Catatan keamanan:** Jangan gunakan `"Resource": ["arn:aws:s3:::bucket-name/*"]` tanpa membatasi action — selalu spesifik action apa yang diizinkan. Jangan beri akses `s3:*` kecuali untuk admin policy terpisah.

---

## 8. Pattern: Penyimpanan Snapshot Berkala

Contoh konteks: perangkat edge mengirim snapshot kamera ke Central Hub, disimpan di MinIO dengan retensi terbatas.

```python
# models.py
class CameraSnapshot(models.Model):
    camera = models.ForeignKey("vigilink.Camera", on_delete=models.CASCADE)
    image = models.ImageField(upload_to="snapshots/%Y/%m/%d/")
    captured_at = models.DateTimeField()
    detection_metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["camera", "-captured_at"]),
        ]
```

```python
# tasks.py — Celery task untuk retensi otomatis (hapus snapshot lama)
from celery import shared_task
from django.utils import timezone
from datetime import timedelta

@shared_task
def cleanup_old_snapshots():
    """Hapus snapshot lebih dari 30 hari — jalankan via Celery Beat harian."""
    cutoff = timezone.now() - timedelta(days=30)
    old_snapshots = CameraSnapshot.objects.filter(captured_at__lt=cutoff)

    for snapshot in old_snapshots.iterator(chunk_size=100):
        snapshot.image.delete(save=False)  # hapus file fisik dari MinIO
    deleted_count = old_snapshots.count()
    old_snapshots.delete()  # hapus record database
    return f"Deleted {deleted_count} old snapshots"
```

```python
# Edge Agent → Central Hub: upload via SSH reverse tunnel + presigned URL
# Edge Agent meminta presigned upload URL dari Central Hub API
@require_POST
def request_snapshot_upload_url(request, camera_id):
    camera = get_object_or_404(Camera, pk=camera_id, api_key=request.headers.get("X-Api-Key"))
    object_key = f"snapshots/{timezone.now():%Y/%m/%d}/{camera.id}_{uuid.uuid4().hex}.jpg"

    presigned_url = generate_put_presigned_url(
        bucket="vigilink-snapshots", key=object_key, expires_in=120,  # singkat — edge langsung upload
    )
    return JsonResponse({"upload_url": presigned_url, "object_key": object_key})
```

### Lifecycle Policy — Auto-Expire di Level MinIO

```bash
# Alternatif ke Celery task: biarkan MinIO yang hapus otomatis
mc ilm rule add myminio/vigilink-snapshots --expire-days 30
```

> **Pilih salah satu:** lifecycle policy MinIO (lebih simpel, less code) ATAU Celery task (lebih fleksibel jika butuh logic tambahan seperti notifikasi sebelum hapus). Jangan pakai keduanya — bisa konflik state antara database record dan file fisik.

---

## 9. Pattern: Database Backup ke MinIO

```bash
#!/bin/bash
# scripts/backup_postgres.sh (lihat juga skill `stack-postgresql`)
pg_dump -Fc app_production | gzip > /tmp/backup_$(date +%Y%m%d).sql.gz
mc cp /tmp/backup_$(date +%Y%m%d).sql.gz myminio/app-backups/postgres/
mc ilm rule add myminio/app-backups --expire-days 90  # retensi 90 hari
```

---

## 10. Multi-Tenant Credential Encryption

Untuk skenario di mana setiap tenant/client punya kredensial storage sendiri (misal: platform multi-klien dengan MinIO terpisah per klien):

```python
# models.py
from cryptography.fernet import Fernet
from django.conf import settings
from django.db import models

def get_fernet():
    return Fernet(settings.STORAGE_ENCRYPTION_KEY.encode())

class TenantStorageConfig(models.Model):
    tenant = models.OneToOneField("core.Organization", on_delete=models.CASCADE)
    endpoint_url = models.URLField()
    bucket_name = models.CharField(max_length=255)
    _access_key = models.BinaryField(db_column="access_key")
    _secret_key = models.BinaryField(db_column="secret_key")

    @property
    def access_key(self) -> str:
        return get_fernet().decrypt(self._access_key).decode()

    @access_key.setter
    def access_key(self, value: str):
        self._access_key = get_fernet().encrypt(value.encode())

    @property
    def secret_key(self) -> str:
        return get_fernet().decrypt(self._secret_key).decode()

    @secret_key.setter
    def secret_key(self, value: str):
        self._secret_key = get_fernet().encrypt(value.encode())
```

```python
# settings/base.py
STORAGE_ENCRYPTION_KEY = env("STORAGE_ENCRYPTION_KEY")  # generate sekali: Fernet.generate_key()
```

> **Jangan pernah** simpan `access_key`/`secret_key` tenant dalam bentuk plaintext di database — selalu lewat Fernet encryption seperti pola di atas.

---

## 11. Monitoring & Operasional

```bash
# Cek ukuran bucket
mc du myminio/app-media

# List object dengan prefix tertentu
mc ls myminio/vigilink-snapshots/snapshots/2026/06/19/

# Cek versioning status (jika diaktifkan untuk audit trail)
mc version info myminio/app-media

# Replikasi bucket ke MinIO lain (disaster recovery)
mc mirror myminio/app-backups secondary-minio/app-backups-replica
```

```python
# Health check MinIO dari Django
from django.http import JsonResponse
import boto3
from botocore.exceptions import ClientError

def storage_health_check(request):
    try:
        client = boto3.client("s3", endpoint_url=settings.MINIO_ENDPOINT, ...)
        client.head_bucket(Bucket="app-media")
        return JsonResponse({"status": "ok"})
    except ClientError:
        return JsonResponse({"status": "error"}, status=503)
```

---

## 12. Anti-Pattern — Hindari Ini

```python
# ❌ Bucket public tanpa alasan jelas
mc anonymous set public myminio/app-media  # ❌ semua orang bisa akses

# ❌ Nama file sequential/predictable
upload_to="documents/doc_1.pdf"  # ❌ mudah di-enumerate (doc_2, doc_3, ...)

# ✅ Gunakan UUID random
upload_to=lambda instance, filename: f"documents/{uuid.uuid4().hex}.pdf"

# ❌ Presigned URL dengan expiry sangat panjang
generate_presigned_url(..., ExpiresIn=604800)  # ❌ 7 hari, terlalu lama untuk most case

# ❌ Expose endpoint MinIO langsung tanpa presigned URL
<img src="http://minio:9000/app-media/avatars/user123.jpg">  # ❌ bucket harus private

# ❌ Simpan credential storage tenant dalam plaintext
class TenantConfig(models.Model):
    secret_key = models.CharField(max_length=255)  # ❌ tidak terenkripsi

# ❌ Lupa validasi content-type/size sebelum upload
# Selalu validasi di service layer SEBELUM file masuk storage

# ❌ Hapus record database tanpa hapus file fisik (orphan files)
document.delete()  # ❌ file di MinIO tetap ada, jadi sampah storage
# ✅
document.file.delete(save=False)
document.delete()
```

---

