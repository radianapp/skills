---
name: stack-minio
description: >-
  Panduan MinIO/S3 dengan Django: setup, STORAGES dengan django-storages, model file, upload lewat service layer, presigned URL untuk file privat, bucket policy, penyimpanan snapshot berkala dengan retensi, backup database ke object storage, dan enkripsi kredensial per tenant. Pakai saat menyimpan, mengunggah, atau mengunduh file, mengatur bucket, atau memberi akses sementara ke file privat.
metadata:
  version: "2.0.1"
  status: active
  domain: stack
  type: knowledge
  phase: build
  roles: "developer, devops"
  tags: "minio, s3, object-storage, presigned-url, django-storages, backup"
  inputs: "kebutuhan penyimpanan file"
  outputs: "konfigurasi storage, service upload/download, kebijakan bucket"
  dependencies: "MinIO/S3 + django-storages + boto3"
  limitations: "Bukan panduan administrasi cluster MinIO"
  example: "Simpan lampiran cuti di MinIO privat dan beri link unduh sementara"
  last-reviewed: "2026-11-28"
---
# MinIO

---

> **Cara memakai**: prinsip dan checklist di file ini selalu berlaku. Detail per topik ada di `references/` (lihat tabel Panduan Detail); baca hanya bagian yang sedang dikerjakan. Konvensi proyek (`AGENTS.md`, `CLAUDE.md`, ADR) menang jika berbeda dengan skill ini.

## 1. Prinsip Utama (Selalu Aktif)

1. **Private by default** — Bucket TIDAK PUBLIC kecuali benar-benar butuh (misal: static assets read-only).
2. **Presigned URL untuk akses temporer** — Jangan pernah expose endpoint MinIO langsung ke client untuk file privat.
3. **Random object name** — Nama file di storage tidak boleh predictable/sequential, cegah directory brute-force.
4. **Bucket per fungsi, bukan per user** — Pisahkan bucket berdasarkan tipe data (media, static, backup, snapshot), bukan satu bucket besar untuk semua.
5. **Expiry time seminimal mungkin** — Presigned URL default short-lived; jangan generate URL valid berhari-hari kecuali ada alasan kuat.
6. **Credential terenkripsi di database** — Jika menyimpan kredensial storage pihak ketiga (multi-tenant), selalu encrypt (Fernet), jangan plaintext.

---

## Panduan Detail

Isi lengkap dipecah per topik agar hanya bagian yang relevan dibaca. Buka file sesuai kebutuhan:

| File | Bagian | Baca saat |
|---|---|---|
| `references/setup.md` | 2. Setup; 3. Django Settings — STORAGES (Django 4.2+); 4. Model dengan File Storage; 5. Upload File — Pattern Service Layer; 6. Presigned URL — Akses Temporer ke File Privat | mengerjakan topik tersebut |
| `references/bucket-policy.md` | 7. Bucket Policy; 8. Pattern: Penyimpanan Snapshot Berkala; 9. Pattern: Database Backup ke MinIO; 10. Multi-Tenant Credential Encryption; 11. Monitoring & Operasional; 12. Anti-Pattern — Hindari Ini | mengerjakan topik tersebut |

## 13. Checklist Sebelum Deploy

- [ ] Bucket private secara default (`mc anonymous set none`)
- [ ] `addressing_style: "path"` di konfigurasi django-storages
- [ ] Upload path menggunakan random/UUID filename, bukan nama asli
- [ ] Presigned URL expiry disesuaikan use case (singkat untuk download, lebih singkat untuk upload form)
- [ ] Validasi content-type dan ukuran file di service layer sebelum upload
- [ ] Lifecycle policy atau Celery task untuk retensi data (snapshot, backup)
- [ ] Credential tenant terenkripsi (Fernet) jika multi-tenant storage
- [ ] File fisik dihapus saat record database dihapus (`file.delete(save=False)`)
- [ ] Health check endpoint tersedia untuk monitoring
- [ ] Backup MinIO sendiri dipertimbangkan (mirror ke instance lain) untuk data kritis

---

## Referensi Cepat

| Kebutuhan | Cara |
|---|---|
| Buat bucket | `mc mb myminio/<bucket-name>` |
| Set private | `mc anonymous set none myminio/<bucket>` |
| Set public read | `mc anonymous set download myminio/<bucket>` |
| Presigned download | `client.generate_presigned_url("get_object", ...)` |
| Presigned upload | `client.generate_presigned_url("put_object", ...)` |
| Lifecycle/retensi | `mc ilm rule add myminio/<bucket> --expire-days N` |
| Cek ukuran bucket | `mc du myminio/<bucket>` |
| Replikasi/mirror | `mc mirror <source> <destination>` |
| Policy granular | `mc admin policy create/attach` |

---

*Skill ini dirancang untuk MinIO self-hosted + django-storages + boto3. Lihat skill `stack-postgresql` untuk strategi backup database, skill `stack-celery` untuk task retensi terjadwal, dan skill `ops-deploy-vps` untuk deployment MinIO via Docker Compose.*
