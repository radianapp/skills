# Django: Upgrade dari 5.2 LTS ke Django 6

Target: **6.2 LTS** (rilis April 2027, didukung sampai April 2030). Sampai 6.2 rilis, naik ke **6.1.x** dan siapkan kode supaya 6.2 hanya kenaikan versi. Django 5.2 LTS didukung sampai April 2028, jadi tidak perlu terburu-buru bila ada paket yang belum kompatibel.

> Lompat versi 5.2 → 6.0 → 6.1 secara berurutan, jalankan test di setiap langkah. Jangan loncat langsung dengan satu perubahan besar.

## 1. Prasyarat

| Hal | Syarat |
|---|---|
| Python | 3.12+ (6.0 mendukung 3.12 sampai 3.14; 6.1 sampai 3.15) |
| PostgreSQL | 15+ untuk 6.1; **16+ untuk 6.2** |
| Test suite | hijau di 5.2, dan `python -Wd manage.py test` tanpa `RemovedInDjango60Warning` |
| Paket pihak ketiga | cek batas `Django<...` di metadata setiap paket (`uv tree`, `uv pip show`) |

Contoh blocker nyata (Desember 2026): `django-celery-beat` 2.9.0 membatasi `Django<6.1`. Ganti dengan `CELERY_BEAT_SCHEDULE` di kode atau tunda sampai ada rilis yang kompatibel. Jangan memakai override resolver untuk memaksa.

## 2. Langkah

1. Di 5.2: jalankan `python -Wd manage.py test`, perbaiki semua deprecation warning.
2. Naikkan Python ke 3.12+ bila belum.
3. `uv add "django>=6.0,<6.1"`, jalankan `manage.py check`, test, dan `makemigrations --check --dry-run`.
4. Perbaiki breaking change di bagian 3.
5. `uv add "django>=6.1,<6.3"`, perbaiki deprecation 6.1 di bagian 4.
6. `check --deploy`, deploy ke staging, cek halaman utama dan alur HTMX.
7. Saat 6.2 LTS rilis: naikkan Postgres ke 16+ **lebih dulu** (dump/restore atau `pg_upgrade`), lalu `uv lock --upgrade-package django`.

## 3. Breaking Change 6.0 yang Sering Kena

| Perubahan | Perbaikan |
|---|---|
| `CheckConstraint(check=Q(...))` dihapus | `CheckConstraint(condition=Q(...), name=...)` |
| `Model.save()` dan `asave()` tidak menerima argumen posisi | `obj.save(update_fields=[...])`, `obj.save(using="x")` |
| `DEFAULT_AUTO_FIELD` default `BigAutoField` | Tulis eksplisit di settings; app lama dengan PK `AutoField` tambahkan `default_auto_field` di `AppConfig` agar tidak muncul migrasi baru |
| `forms.URLField` default skema `https` | Cek test yang mengharapkan `http://` |
| API email lama (`SafeMIMEText` dll.) diganti API modern | Cek kode yang membangun pesan MIME manual |
| `DEFAULT_FILE_STORAGE`, `STATICFILES_STORAGE` (dihapus sejak 5.1) | Pakai `STORAGES` (lihat `settings.md`) |
| Python < 3.12 tidak didukung | Naikkan Python |

## 4. Deprecation 6.1 yang Perlu Dibereskan

| Perubahan | Perbaikan |
|---|---|
| `select_related()` tanpa argumen deprecated | Sebut relasi: `select_related("author")` |
| `EMAIL_BACKEND` dan `EMAIL_*` deprecated | `MAILERS` (lihat `settings.md`) |
| `SIGNED_COOKIE_LEGACY_SALT_FALLBACK` default `False` | Cookie bertanda tangan lama bisa tidak valid; sesi/token terkait perlu dibuat ulang setelah deploy |

## 5. Fitur Baru yang Layak Diadopsi (Bertahap)

| Fitur | Ganti | Prioritas |
|---|---|---|
| `SECURE_CSP` + `ContentSecurityPolicyMiddleware` | `django-csp` | Tinggi: mulai dengan `SECURE_CSP_REPORT_ONLY` |
| Template partials | file `_fragment.html` untuk fragment satu halaman | Sedang: untuk kode baru |
| `STORAGES` + `storages.backends.s3.S3Storage` | `storages.backends.s3boto3.S3Boto3Storage` (lama) | Tinggi bila belum |
| `django.core.cache.backends.redis.RedisCache` | `django-redis` | Rendah: ganti hanya bila tidak memakai fitur khusus django-redis |
| Fetch mode `FETCH_PEERS` / `FETCH_RAISE` | N+1 tidak sengaja | Sedang: `FETCH_RAISE` di test |
| `on_delete=DB_CASCADE` | cascade ORM untuk tabel besar | Rendah, dengan syarat tanpa signal |
| `django.tasks` | belum mengganti Celery | Tidak untuk production |

## 6. Menyiapkan 6.2 LTS

- Jangan memakai fitur yang sudah deprecated di 6.1; 6.2 menghapus yang deprecated lebih dulu.
- Tetapkan batas `"django>=6.1,<6.3"` agar 6.2 terambil saat `uv lock --upgrade`.
- Catat di ADR: "Django 6.2 LTS, upgrade dari 6.1 setelah rilis dan suite hijau di staging".
- Baca release notes 6.2 saat terbit (https://docs.djangoproject.com/en/dev/releases/) dan perbarui skill ini; isi bagian 3-5 di atas berasal dari rilis 6.0 dan 6.1.

## 7. Checklist

- [ ] Test hijau di 5.2 tanpa deprecation warning
- [ ] Python 3.12+
- [ ] Semua paket pihak ketiga kompatibel (`uv lock` selesai tanpa override)
- [ ] `makemigrations --check` bersih setelah naik versi
- [ ] `CheckConstraint(condition=)`, `save()` tanpa argumen posisi, `STORAGES`, `MAILERS`
- [ ] `check --deploy` bersih; CSP diuji di report-only lalu enforce
- [ ] Staging sudah menjalankan alur utama; rollback plan (tag image lama) siap
- [ ] PostgreSQL 16+ sebelum naik ke 6.2
