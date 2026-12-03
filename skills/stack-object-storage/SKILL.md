---
name: stack-object-storage
description: >-
  Panduan object storage S3-agnostik untuk Django: django-storages (STORAGES), model file, upload lewat service layer, presigned URL untuk unduh dan upload langsung dari browser (POST dengan batas ukuran plus verifikasi sesudahnya), penghapusan file yang ikut transaksi, lifecycle/retensi, backup ke bucket, kredensial per tenant, serta pemilihan backend dan migrasi dari MinIO. MinIO Community Edition sudah diarsipkan (Apr 2026) dan tidak punya image resmi lagi; skill ini memuat status itu, jalur pin/bangun sendiri untuk instalasi lama, dan Garage sebagai pilihan untuk proyek baru. Dulunya bernama stack-minio. Pakai saat menyimpan, mengunggah, atau mengunduh file, mengatur bucket, memberi akses sementara ke file privat, atau saat user menyebut MinIO, S3, Garage, SeaweedFS, django-storages, presigned URL.
metadata:
  version: "3.0.0"
  status: active
  domain: stack
  type: knowledge
  phase: build
  roles: "developer, devops"
  tags: "object-storage, s3, stack-minio, minio, garage, presigned-url, django-storages, backup, migrasi"
  inputs: "kebutuhan penyimpanan file; backend S3 yang dipakai atau akan dipakai"
  outputs: "konfigurasi storage, helper presigned/finalize, service upload, rencana retensi, rencana migrasi backend"
  dependencies: "django-storages[s3] 1.14+, boto3, backend yang kompatibel S3 (Garage, MinIO lama, SeaweedFS, AWS S3)"
  limitations: "Bukan panduan administrasi cluster. Kode diuji terhadap emulator S3 (moto), bukan terhadap MinIO atau Garage sungguhan; perilaku yang berbeda per backend ditandai di tabel. Fakta MinIO, Garage, dan SeaweedFS bertanggal; cek ulang sebelum memutuskan."
  example: "Simpan lampiran cuti di bucket privat, beri link unduh 5 menit, dan rencanakan keluar dari MinIO"
  last-reviewed: "2026-12-03"
---

# Object Storage (S3) untuk Django

> Nama lama skill ini: `stack-minio`. Diganti karena isinya sudah netral vendor dan MinIO tinggal pilihan legacy.

> **Cara memakai**: prinsip dan checklist di file ini selalu berlaku. Detail ada di `references/` (tabel di bawah); baca hanya yang sedang dikerjakan. Konvensi proyek (`AGENTS.md`, ADR) menang bila berbeda. Agen tidak menjalankan perintah server (`docker`, `sudo`); berikan perintahnya untuk dijalankan user dan jangan pernah menulis kunci akses asli ke file.

## Status MinIO (per 2026-12-03, cek ulang)

MinIO Community Edition **tidak lagi dipelihara**: rilis terakhir `RELEASE.2025-10-15T17-29-55Z`, mode pemeliharaan sejak 3 Des 2025, repo diarsipkan 25 Apr 2026, dan image resmi tidak bisa ditarik anonim lagi (dilaporkan sejak Sep 2026). Lisensi tetap AGPLv3; versi komersialnya bernama AIStor. Konsekuensi: **proyek baru jangan memilih MinIO**, dan `minio/minio:latest` bukan lagi image yang bisa diandalkan. Instalasi lama tetap jalan, tetapi tidak menerima perbaikan keamanan; rencanakan migrasi (`references/backend-dan-migrasi.md`).

Karena itu kode aplikasi harus **netral vendor**: hanya S3 API lewat django-storages/boto3, semua nilai dari env `S3_*`. Memindah backend lalu cukup mengganti env dan menyalin objek.

## 1. Prinsip Utama

1. **Private by default** — bucket tidak publik. Akses file lewat view yang memeriksa pemilik lalu mengarahkan ke URL bertanda tangan berumur pendek. Jangan pakai `file.url` di template: ia memakai endpoint internal (mis. `http://garage:3900`) yang tidak terjangkau browser dan kedaluwarsa.
2. **Server yang membuat nama objek** — `uuid4().hex` plus ekstensi dari daftar izin. Nama asli disimpan di kolom DB, tidak pernah masuk key. Ini juga menutup path traversal dan ekstensi aneh (`evil.php`, `a.`, 300 karakter).
3. **Tanda tangan untuk browser memakai endpoint publik** — penandatanganan SigV4 berjalan offline, jadi klien kedua dengan `S3_PUBLIC_ENDPOINT_URL` bisa menandatangani untuk browser sementara Django berbicara ke endpoint internal. Reverse proxy wajib meneruskan header `Host` apa adanya (bagian dari tanda tangan; belum diuji di sini).
4. **Upload langsung = POST bertanda tangan + finalize** — presigned PUT tidak bisa membatasi ukuran. Pakai presigned POST dengan `content-length-range`, lalu **selalu** verifikasi di server sebelum menyimpan key (`head_object`, ukuran, tipe, byte awal, awalan milik tenant). Jangan mengandalkan backend menegakkan syarat itu: emulator moto yang dipakai untuk menguji ternyata menerima file melebihi `content-length-range`.
5. **Kedaluwarsa sependek mungkin** — 300 detik untuk unduh, 300 untuk upload; lebih panjang butuh alasan tertulis.
6. **File dihapus setelah transaksi commit** — `post_delete` + `transaction.on_commit`. Menghapus record tanpa file meninggalkan sampah; menghapus file sebelum DB commit meninggalkan record yatim.
7. **Cek kemampuan backend sebelum memakai fiturnya** — bucket policy, versioning, object lock, dan lifecycle berbeda antar backend (tabel di `backend-dan-migrasi.md`). Garage, misalnya, tidak punya bucket policy maupun versioning.
8. **Kredensial pihak ketiga terenkripsi** — Fernet; baca `BinaryField` lewat `bytes(...)`, rotasi dengan `MultiFernet`.

## Panduan Detail

| File | Isi | Baca saat |
|---|---|---|
| `references/backend-dan-migrasi.md` | Memilih backend; MinIO legacy (pin digest, bangun dari sumber); Garage; SeaweedFS; tabel kemampuan; rencana migrasi dan skrip verifikasi | memilih atau mengganti backend, menyebut MinIO |
| `references/setup.md` | Settings `S3_OPTIONS` + `STORAGES`, `.env.example`, model dengan path aman, service upload, view HTMX | menyiapkan storage dan upload lewat Django |
| `references/presigned-url.md` | Helper `storage.py`: unduh, presigned POST, `finalize_upload`, klien publik vs internal, JS upload | unduh privat atau upload langsung dari browser |
| `references/bucket-policy.md` | Akses per backend, lifecycle/retensi, snapshot berkala, backup database, kredensial tenant, health check, anti-pattern | retensi, backup, multi-tenant, operasional |

## 2. Checklist Sebelum Deploy

- [ ] Backend dipilih dengan sadar: bukan MinIO untuk proyek baru; bila MinIO lama, image di-pin per digest dan rencana migrasi tercatat
- [ ] Semua nilai dari env `S3_*`; tidak ada kunci di repo, compose, atau `docs`; `.env.example` hanya berisi `CHANGE_ME`
- [ ] Bucket privat; endpoint storage tidak dipublikasikan langsung kecuali lewat proxy yang disengaja
- [ ] Key objek dibuat server (uuid + ekstensi izin); nama asli di kolom DB
- [ ] Unduh lewat view yang memeriksa pemilik + URL bertanda tangan 300 detik; tidak ada `file.url` di template
- [ ] Upload langsung memakai POST + `finalize_upload`; tidak ada presigned PUT dengan nama dari klien
- [ ] `client_max_body_size` Nginx dan batas ukuran di service sesuai
- [ ] `post_delete` + `on_commit` menghapus file; tidak ada `delete()` massal yang melewatinya (`_raw_delete`)
- [ ] Retensi diatur di satu tempat (lifecycle bucket ATAU task Celery), dengan batas backend dipahami
- [ ] Backup database punya salinan di luar host; lifecycle backup dipasang sekali (idempoten)
- [ ] Health check tidak membocorkan detail dan tidak publik
- [ ] Salinan kedua untuk data kritis (mirror ke backend lain) dan uji pemulihan dijadwalkan

## Referensi Cepat

| Kebutuhan | Cara |
|---|---|
| URL unduh privat | `presigned_download(key, nama_asli, expires=300)` (`presigned-url.md`) |
| Upload langsung | `presigned_upload(...)` → browser POST → `finalize_upload(...)` |
| Cek objek ada | `default_storage.exists(name)` atau `head_object` |
| Hapus file | `storage.delete(name)` di `on_commit` |
| Lifecycle portabel | `put_bucket_lifecycle_configuration` via boto3 (idempoten) |
| Bandingkan dua bucket | `verify_migration.py` (`backend-dan-migrasi.md`) |
| Backup | `pg_dump -Fc` lalu `upload_file` ke bucket backup |

---

*Terkait: `stack-postgresql` (backup database; contohnya memakai `mc`, yang bekerja dengan backend S3 mana pun), `stack-celery` (task retensi), `stack-django` (compose dan settings), `ops-deploy-vps` (deploy).*
