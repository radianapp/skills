# Akses, Retensi, Backup, dan Operasional

Diuji terhadap moto: lifecycle idempoten, unggah backup dengan `upload_file`, Fernet dengan `bytes(...)` dan `MultiFernet.rotate`. Tidak diuji: perintah `mc`, `rclone`, `garage`, perilaku lifecycle di backend sungguhan, task Celery.

## 1. Akses: bucket tetap privat

Aplikasi memegang satu kunci per bucket. Browser tidak pernah menerima kunci, hanya URL atau POST bertanda tangan umur pendek.

| Backend | Cara membatasi |
|---|---|
| Garage | izin per kunci per bucket: `garage bucket allow --read --write app-media --key app-key`; tidak ada bucket policy maupun ACL |
| MinIO lama | policy IAM per pengguna, contoh di bawah |
| Lainnya | cek dokumentasi backend; jangan mengandaikan policy ada |

Policy MinIO untuk kunci aplikasi (akses sempit, bukan `s3:*`):

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:PutObject", "s3:DeleteObject", "s3:ListBucket"],
      "Resource": ["arn:aws:s3:::app-media", "arn:aws:s3:::app-media/*"]
    }
  ]
}
```

```bash
mc admin policy create <alias> app-policy ./policy.json
mc admin policy attach <alias> app-policy --user app-user
```

Aset yang benar-benar publik (logo, ilustrasi) dilayani Nginx atau CDN dari berkas statis, bukan dengan membuka bucket. Dengan begitu aturan "bucket privat" tidak punya pengecualian.

## 2. Lifecycle / retensi portabel

Satu cara untuk semua backend: S3 API lewat boto3, bukan `mc ilm` (khusus MinIO). `put_bucket_lifecycle_configuration` **mengganti seluruh konfigurasi**, jadi kirim semua aturan sekaligus; memanggilnya dua kali menghasilkan tetap satu aturan (diuji).

```python
# apps/files/management/commands/ensure_lifecycle.py
from django.conf import settings
from django.core.management.base import BaseCommand

from apps.files.storage import internal_client

RULES = {
    # bucket -> aturan. Garage hanya mendukung Expiration dan AbortIncompleteMultipartUpload.
    "app-backups": [
        {
            "ID": "expire-backups",
            "Status": "Enabled",
            "Filter": {"Prefix": "postgres/"},
            "Expiration": {"Days": 90},
            "AbortIncompleteMultipartUpload": {"DaysAfterInitiation": 2},
        }
    ],
    "app-snapshots": [
        {
            "ID": "expire-snapshots",
            "Status": "Enabled",
            "Filter": {"Prefix": "snapshots/"},
            "Expiration": {"Days": 30},
            "AbortIncompleteMultipartUpload": {"DaysAfterInitiation": 2},
        }
    ],
}


class Command(BaseCommand):
    help = "Pasang aturan lifecycle (idempoten)."

    def handle(self, *args, **opts):
        client = internal_client()
        for bucket, rules in RULES.items():
            client.put_bucket_lifecycle_configuration(
                Bucket=bucket, LifecycleConfiguration={"Rules": rules}
            )
            self.stdout.write(f"{bucket}: {len(rules)} aturan")
```

Kunci aplikasi harus berhak mengubah lifecycle; bila tidak, jalankan perintah ini dengan kunci admin sekali saat deploy, bukan di aplikasi.

**Pilih satu penegak retensi per data.** Lifecycle bucket menghapus objek tanpa menyentuh database, jadi cocok untuk data tanpa baris DB (backup) atau bila baris DB tidak masalah menunjuk file kosong. Bila baris DB harus ikut hilang atau butuh logika tambahan (notifikasi), pakai task Celery di bagian 3 dan jangan pasang lifecycle pada prefix yang sama.

## 3. Snapshot berkala dengan retensi (Celery)

```python
# apps/vigilink/models.py
class CameraSnapshot(models.Model):
    camera = models.ForeignKey("vigilink.Camera", on_delete=models.CASCADE)
    image = models.ImageField(upload_to=snapshot_path, max_length=255)
    captured_at = models.DateTimeField()
    detection_metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        indexes = [models.Index(fields=["camera", "-captured_at"])]


@receiver(post_delete, sender=CameraSnapshot)
def delete_snapshot_file(sender, instance, **kwargs):
    name, storage = instance.image.name, instance.image.storage
    if name:
        transaction.on_commit(lambda: storage.delete(name))
```

```python
# apps/vigilink/tasks.py
from datetime import timedelta

from celery import shared_task
from django.utils import timezone


@shared_task
def cleanup_old_snapshots(days: int = 30, batch: int = 500) -> int:
    """Hapus per batch; file ikut terhapus lewat post_delete setelah commit."""
    cutoff = timezone.now() - timedelta(days=days)
    total = 0
    while True:
        ids = list(
            CameraSnapshot.objects.filter(captured_at__lt=cutoff).values_list("pk", flat=True)[:batch]
        )
        if not ids:
            return total
        CameraSnapshot.objects.filter(pk__in=ids).delete()
        total += len(ids)
```

Perbaikan dari versi lama: tidak menghitung `count()` sesudah menghapus, tidak menghapus file sebelum baris DB (bila DB gagal, baris menunjuk file yang sudah hilang), dan tidak memegang ribuan objek sekaligus. Jadwalkan lewat Celery Beat (lihat `stack-celery`).

Perangkat edge (klien non-browser) meminta izin unggah dari Central Hub: gunakan presigned PUT dengan `ContentType` tertanda tangan, key dibuat server (`new_key("snapshots/<camera_id>", ext=".jpg")`), umur 120 detik, autentikasi kunci API perangkat, dan `finalize_upload` sebelum baris dibuat.

## 4. Backup database ke bucket

`pg_dump -Fc` sudah terkompresi; jangan dialirkan lagi ke `gzip`. Skema backup lengkap, retensi, dan uji pemulihan ada di `stack-postgresql`; bagian ini hanya soal unggahan.

```bash
#!/usr/bin/env bash
# scripts/backup_postgres.sh — dijalankan user/cron, bukan agen
set -euo pipefail
STAMP="$(date +%Y%m%d-%H%M%S)"
DUMP="$(mktemp --suffix=.dump)"
trap 'rm -f "$DUMP"' EXIT
pg_dump --format=custom --file="$DUMP" "$DATABASE_URL"
python scripts/upload_backup.py "$DUMP" "postgres/app-${STAMP}.dump"
```

```python
# scripts/upload_backup.py  (env S3_*, bucket dari S3_BACKUP_BUCKET)
import os
import sys

import boto3
from boto3.s3.transfer import TransferConfig
from botocore.config import Config


def main(path: str, key: str) -> None:
    client = boto3.client(
        "s3",
        endpoint_url=os.environ["S3_ENDPOINT_URL"],
        aws_access_key_id=os.environ["S3_ACCESS_KEY"],
        aws_secret_access_key=os.environ["S3_SECRET_KEY"],
        region_name=os.environ.get("S3_REGION", "us-east-1"),
        config=Config(signature_version="s3v4", s3={"addressing_style": "path"}),
    )
    client.upload_file(path, os.environ["S3_BACKUP_BUCKET"], key, Config=TransferConfig())
    head = client.head_object(Bucket=os.environ["S3_BACKUP_BUCKET"], Key=key)
    if head["ContentLength"] != os.path.getsize(path):
        raise SystemExit("ukuran objek tidak sama dengan berkas lokal")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
```

Lifecycle backup dipasang sekali lewat `ensure_lifecycle` (bagian 2); skrip lama yang memanggil `mc ilm rule add` di tiap backup menambah aturan duplikat. Backup yang hanya ada di bucket yang sama dengan data bukan backup: sediakan salinan di backend atau host lain.

## 5. Kredensial storage per tenant

Untuk platform dengan storage terpisah per klien. Dua jebakan pada versi lama: `BinaryField` dari PostgreSQL dapat berupa `memoryview`, dan `Fernet.decrypt` menolaknya (`TypeError: token must be bytes or str`, diuji); dan satu kunci tunggal tidak bisa dirotasi.

```python
# apps/core/models.py
from cryptography.fernet import Fernet, MultiFernet
from django.conf import settings
from django.db import models


def get_fernet() -> MultiFernet:
    # STORAGE_ENCRYPTION_KEYS = [kunci_baru, kunci_lama]; enkripsi memakai yang pertama
    return MultiFernet([Fernet(k.encode()) for k in settings.STORAGE_ENCRYPTION_KEYS])


class TenantStorageConfig(models.Model):
    tenant = models.OneToOneField("core.Organization", on_delete=models.CASCADE)
    endpoint_url = models.URLField()
    bucket_name = models.CharField(max_length=255)
    _access_key = models.BinaryField(db_column="access_key")
    _secret_key = models.BinaryField(db_column="secret_key")

    @property
    def access_key(self) -> str:
        return get_fernet().decrypt(bytes(self._access_key)).decode()

    @access_key.setter
    def access_key(self, value: str):
        self._access_key = get_fernet().encrypt(value.encode())

    @property
    def secret_key(self) -> str:
        return get_fernet().decrypt(bytes(self._secret_key)).decode()

    @secret_key.setter
    def secret_key(self, value: str):
        self._secret_key = get_fernet().encrypt(value.encode())

    def rotate_encryption(self):
        f = get_fernet()
        self._access_key = f.rotate(bytes(self._access_key))
        self._secret_key = f.rotate(bytes(self._secret_key))
        self.save(update_fields=["_access_key", "_secret_key"])
```

```python
# settings/base.py
STORAGE_ENCRYPTION_KEYS = env.list("STORAGE_ENCRYPTION_KEYS")  # kunci dibuat sekali: Fernet.generate_key()
```

Kunci enkripsi disimpan di secret manager/env, tidak di database dan tidak di repo. Setelah merotasi semua baris, buang kunci lama dari daftar. Jangan menampilkan atau me-log nilai terdekripsi.

## 6. Health check

```python
from django.http import JsonResponse
from botocore.exceptions import BotoCoreError, ClientError

from apps.files.storage import internal_client


def storage_health(request):
    """Batasi ke jaringan internal atau staf; jangan publik."""
    try:
        internal_client().head_bucket(Bucket=settings.S3_OPTIONS["bucket_name"])
    except (ClientError, BotoCoreError):
        return JsonResponse({"status": "error"}, status=503)  # tanpa detail
    return JsonResponse({"status": "ok"})
```

## 7. Anti-pattern

| Jangan | Kenapa | Gantinya |
|---|---|---|
| `mc anonymous set public` pada bucket media | semua orang bisa membaca dan mengenumerasi | bucket privat + URL bertanda tangan; aset publik lewat Nginx/CDN |
| `ext = filename.split(".")[-1]` | menerima ekstensi apa pun | `safe_ext` dengan daftar izin |
| memasukkan nama asli ke key (`f"{uuid}_{filename}"`) | karakter aneh, `..`, kebocoran data pribadi | key dari server, nama asli di kolom DB |
| presigned PUT dari browser dengan nama dari klien | ukuran tidak terbatas, key diatur klien | presigned POST + `finalize_upload` |
| mempercayai `uploaded.content_type` | klaim klien | periksa byte awal |
| `file.url` di template | host internal, kedaluwarsa, bisa tersimpan di cache | view unduh + URL 300 detik |
| presigned URL berhari-hari | tautan bocor tetap berlaku | 300 detik; tulis alasan bila lebih |
| `document.delete()` tanpa penghapus file | file yatim | `post_delete` + `on_commit` |
| menghapus file sebelum DB commit | baris menunjuk file hilang bila rollback | `on_commit` |
| `gzip` di atas `pg_dump -Fc` | kompresi ganda, tanpa manfaat | dump custom langsung |
| `mc ilm rule add` di tiap backup | aturan duplikat | `ensure_lifecycle` sekali |
| kata sandi atau kunci di compose/`docker run`/dokumen | bocor lewat repo dan riwayat shell | env/secret manager, `.env.example` berisi `CHANGE_ME` |
| `minio/minio:latest` | proyek diarsipkan, tag mengambang | lihat `backend-dan-migrasi.md` |
| kredensial tenant plaintext atau `Fernet.decrypt(memoryview)` | bocor / `TypeError` | `MultiFernet` dan `bytes(...)` |
