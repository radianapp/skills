# Backend S3: Memilih dan Bermigrasi

Fakta di file ini bertanggal **2026-12-03**. Garage diverifikasi dari dokumentasinya; MinIO dari pengumuman dan arsip repo; SeaweedFS **hanya dari sumber sekunder** (belum dibaca dari dokumentasi resmi). Tidak satu pun dijalankan sebagai server di sesi verifikasi: kode diuji terhadap moto, emulator S3.

## 1. Memilih backend

| Situasi | Pilihan |
|---|---|
| Boleh memakai layanan terkelola | S3 atau layanan S3-kompatibel terkelola; ganti env saja |
| Self-hosted, proyek baru, kebutuhan sederhana (dokumen, media, backup) | **Garage** |
| Self-hosted, butuh versioning/object lock/bucket policy | Evaluasi dulu (SeaweedFS, atau layanan terkelola); Garage tidak punya fitur itu |
| Sudah memakai MinIO CE | Tetap jalan dengan syarat di bagian 3, dan jadwalkan migrasi |
| Kode lama mengandalkan `mc admin` atau fitur khusus MinIO | Pisahkan dari kode aplikasi sebelum migrasi |

## 2. Tabel kemampuan (yang dipakai skill ini)

| Kemampuan | MinIO CE (arsip) | Garage v2.6.0 | SeaweedFS (sekunder) |
|---|---|---|---|
| Presigned GET/PUT (SigV4) | ya | ya | ya |
| Presigned POST (PostObject) | ya | ya | belum diverifikasi |
| Multipart upload | ya | ya | ya |
| CORS bucket | ya | ya | belum diverifikasi |
| Bucket policy JSON | ya | **tidak** | sebagian, belum diverifikasi |
| ACL objek | ya | **tidak** | belum diverifikasi |
| Versioning / object lock | ya | **tidak** | belum diverifikasi |
| Lifecycle | ya | **sebagian**: hanya Expiration dan AbortIncompleteMultipartUpload | belum diverifikasi |
| Izin akses | policy IAM (`mc admin policy`) | per kunci per bucket (`garage bucket allow`) | konfigurasi sendiri |
| Region | bebas | `s3_region` di konfigurasi (nilai contoh `garage`) harus sama dengan `S3_REGION` | belum diverifikasi |
| Lisensi | AGPLv3 | AGPL | Apache-2.0 (sekunder) |

Aturan praktis: kode aplikasi hanya memakai baris bertanda "ya" di kolom backend yang dipilih, dan **hanya** Expiration + AbortIncompleteMultipartUpload bila Garage. Garage tidak menegakkan akses lewat policy, jadi "privat" dijaga lewat izin kunci: aplikasi memegang satu kunci per bucket, tidak ada kunci yang dibagikan ke browser (browser hanya menerima URL/POST bertanda tangan).

## 3. MinIO lama: tetap jalan, dengan syarat

1. **Jangan `latest`, jangan tag mengambang.** Pin per digest dari image yang sudah ada di server atau registri internal: `docker image inspect --format '{{index .RepoDigests 0}}' <image>` lalu tulis `image: <repo>@sha256:...` di compose. Simpan salinannya di registri internal agar tidak hilang.
2. **Image resmi tidak bisa diandalkan.** Image terakhir yang beredar bertag `RELEASE.2025-09-07T16-13-09Z` hanya ada di mirror pihak ketiga; jangan menarik image mirror tanpa memeriksa pembuatnya. Pilihan lain: bangun dari sumber yang diarsipkan (`go install` pada tag rilis terakhir, bungkus Dockerfile sendiri) dan simpan hasilnya di registri internal. Keduanya tanpa dukungan dan tanpa tambalan keamanan.
3. **Kurangi paparan**: tanpa `ports` publik, konsol (9001) hanya lewat terowongan SSH atau Nginx dengan autentikasi, kredensial root dari env/secret (bukan kata sandi di perintah `docker run`), kunci akses aplikasi terpisah dengan policy sempit.
4. **Catat di ADR**: tanggal keputusan bertahan, kriteria pindah (mis. kerentanan terbuka tanpa tambalan), dan pemilik rencana migrasi.

## 4. Garage untuk proyek baru

Sumber: dokumentasi Garage; perintah di bawah belum dijalankan di sini, jalankan sebagai user dan sesuaikan nama.

```bash
# Setelah container Garage hidup dan layout sudah di-assign dan di-apply (lihat dokumentasi cluster)
garage bucket create app-media
garage key create app-key                 # menampilkan access key dan secret; simpan ke secret manager, bukan repo
garage bucket allow --read --write --owner app-media --key app-key
garage bucket info app-media
```

Kerangka layanan compose (pin versi, tanpa port publik; Nginx yang mem-proxy ke port S3 internal bila perlu domain publik):

```yaml
services:
  garage:
    image: dxflrs/garage:v2.6.0      # pin; naikkan setelah membaca catatan rilis
    restart: unless-stopped
    volumes:
      - ./garage.toml:/etc/garage.toml:ro
      - garage_meta:/var/lib/garage/meta
      - garage_data:/var/lib/garage/data
    # tanpa ports: hanya jaringan internal; publikasi lewat nginx
volumes:
  garage_meta:
  garage_data:
```

`garage.toml` memuat direktori metadata dan data, mesin DB, faktor replikasi, alamat RPC dan `rpc_secret`, serta bagian `[s3_api]` (`s3_region`, `api_bind_addr`). Nilai `rpc_secret` dibuat sendiri (`openssl rand -hex 32`) dan tidak dikomit; salin kunci dan contoh lengkap dari dokumentasi versi yang dipakai, jangan dari ingatan.

Env aplikasi untuk Garage: `S3_ENDPOINT_URL=http://garage:3900` (port S3 bawaan dokumentasi), `S3_REGION=<sama dengan s3_region>`, `S3_ADDRESSING_STYLE=path`.

## 5. Rencana migrasi (MinIO → backend lain)

Urutan yang aman; tiap langkah bisa diulang tanpa merusak sumber:

1. **Bekukan fitur khusus**: pastikan kode tidak memanggil `mc admin` atau fitur yang tidak ada di tujuan (versioning, policy).
2. **Siapkan tujuan** dengan bucket dan kunci baru (bagian 4). Biarkan sumber tetap melayani produksi.
3. **Salin penuh**: `rclone sync` atau `mc mirror` dari sumber ke tujuan (alat salinan, bukan kode aplikasi). Belum diuji di sini; jalankan dulu dengan `--dry-run`.
4. **Verifikasi**: jalankan `verify_migration.py` (di bawah) sampai tidak ada selisih, lalu periksa semua nama file di database ada di tujuan (bagian 6).
5. **Potong**: jadwalkan jendela singkat; hentikan penulisan, salin delta (ulang langkah 3 dan 4), ganti env `S3_*`, deploy, uji unggah dan unduh nyata.
6. **Pertahankan sumber** read-only minimal satu siklus backup; hapus sesudah pemulihan dari backup teruji.

Pegang satu aturan: ETag tidak dibandingkan, karena objek multipart punya ETag yang berbeda antar backend; bandingkan **kunci dan ukuran**.

### verify_migration.py

Diuji terhadap moto (satu objek hilang dan satu berbeda ukuran terdeteksi).

```python
"""Bandingkan dua bucket S3: kunci hilang, ukuran beda, kunci berlebih."""
import os
import sys

import boto3


def client(prefix: str):
    return boto3.client(
        "s3",
        endpoint_url=os.environ[f"{prefix}_ENDPOINT_URL"],
        aws_access_key_id=os.environ[f"{prefix}_ACCESS_KEY"],
        aws_secret_access_key=os.environ[f"{prefix}_SECRET_KEY"],
        region_name=os.environ.get(f"{prefix}_REGION", "us-east-1"),
    )


def listing(c, bucket: str) -> dict[str, int]:
    out = {}
    for page in c.get_paginator("list_objects_v2").paginate(Bucket=bucket):
        for obj in page.get("Contents", []):
            out[obj["Key"]] = obj["Size"]
    return out


def main(src_bucket: str, dst_bucket: str) -> int:
    a = listing(client("SRC"), src_bucket)
    b = listing(client("DST"), dst_bucket)
    missing = sorted(set(a) - set(b))
    differ = sorted(k for k in set(a) & set(b) if a[k] != b[k])
    extra = sorted(set(b) - set(a))
    print(f"sumber={len(a)} tujuan={len(b)} hilang={len(missing)} beda_ukuran={len(differ)} berlebih={len(extra)}")
    for label, keys in (("HILANG", missing), ("BEDA", differ)):
        for k in keys[:20]:
            print(label, k)
    return 1 if missing or differ else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
```

Kredensial dibaca dari env `SRC_*` dan `DST_*` yang diisi user saat menjalankan; jangan menaruhnya di skrip.

## 6. Cek nama file di database

```python
# apps/files/management/commands/check_files.py
from django.core.management.base import BaseCommand

from apps.files.models import Document


class Command(BaseCommand):
    help = "Pastikan setiap Document.file ada di storage aktif."

    def handle(self, *args, **opts):
        missing = 0
        for doc in Document.objects.exclude(file="").iterator(chunk_size=200):
            if not doc.file.storage.exists(doc.file.name):
                missing += 1
                self.stderr.write(f"HILANG pk={doc.pk} {doc.file.name}")
        self.stdout.write(f"selesai, hilang={missing}")
        if missing:
            raise SystemExit(1)
```

`exists()` memanggil satu request per file; untuk jutaan file, bandingkan dengan daftar kunci dari `verify_migration.py`.
