---
name: stack-django
description: >-
  Panduan Django 5 untuk aplikasi web server-rendered: struktur project dan app (folder per objek), abstract base model, view dengan pola HTMX, service dan selector layer, form, URL, template, settings berlapis, keamanan, dan isolasi multi-tenant. Pakai saat membuat atau mengubah kode Django (model, view, form, URL, settings, app baru) atau meninjau struktur project Django. Bukan untuk endpoint REST (pakai stack-drf) atau background task (stack-celery).
metadata:
  version: "2.0.0"
  status: active
  domain: stack
  type: knowledge
  phase: build
  roles: "developer, architect"
  tags: "django, python, service-layer, htmx, project-structure, multi-tenant"
  inputs: "project Django dan fitur yang dikerjakan"
  outputs: "kode Django sesuai pola, dengan test"
  dependencies: "Proyek Django 5"
  limitations: "Spesifik Django server-rendered; API REST di stack-drf, task di stack-celery"
  example: "Tambahkan app articles dengan model, service layer, dan view HTMX"
  last-reviewed: "2026-11-28"
---
# Django

> **Cara memakai**: prinsip dan checklist di file ini selalu berlaku. Detail per topik ada di `references/` (lihat tabel Panduan Detail); baca hanya bagian yang sedang dikerjakan. Konvensi proyek (`AGENTS.md`, `CLAUDE.md`, ADR) menang jika berbeda dengan skill ini.

## Panduan Penggunaan Skill Ini

Skill ini berisi **instruksi operasional** untuk AI/LLM saat mengerjakan
tugas berbasis Django. Baca seluruh bagian yang relevan sebelum menghasilkan
output. Gunakan checklist di akhir tiap section untuk verifikasi sebelum
mengirimkan jawaban.

---

## 1. Prinsip Utama (Selalu Aktif)

Sebelum menulis satu baris kode pun, terapkan prinsip berikut:

1. **Explicitness over magic** — Tulis kode yang jelas, bukan yang pintar.
2. **Fat models, thin views** — Logika bisnis di model/service layer, bukan di view.
3. **Service Layer** — Untuk operasi lintas-model atau logika kompleks, buat `services.py`.
4. **Fail fast** — Validasi input sedini mungkin (form/serializer), jangan di dalam view.
5. **Django conventions first** — Ikuti konvensi Django sebelum membuat abstraksi sendiri.
6. **Security by default** — CSRF, permission check, dan input sanitization adalah default, bukan opsional.
7. **Uv untuk dependency** — Selalu gunakan `uv add <package>`, bukan `pip install`.

---

## Panduan Detail

Isi lengkap dipecah per topik agar hanya bagian yang relevan dibaca. Buka file sesuai kebutuhan:

| File | Bagian | Baca saat |
|---|---|---|
| `references/struktur-project.md` | 2. Struktur Project; 2.1 Restrukturisasi: Folder per Objek (`models/`, `views/`); 3. Models; 4. Views | mengerjakan topik tersebut |
| `references/service-selector-layer.md` | 5. Service & Selector Layer; 6. Forms; 7. URLs; 8. Templates (HTMX + PicoCSS); 9. Celery Tasks | mengerjakan topik tersebut |
| `references/settings.md` | 10. Settings; 11. Custom User Model; 13. Performance Patterns; 14. Testing; 15. Management Commands; 17. Pola Arsitektur Tambahan | mengerjakan topik tersebut |

## 12. Security Checklist

Sebelum deploy ke production, verifikasi:

- [ ] `DEBUG = False`
- [ ] `SECRET_KEY` dari environment variable, bukan hardcoded
- [ ] `ALLOWED_HOSTS` dikonfigurasi dengan benar
- [ ] `SECURE_SSL_REDIRECT = True`
- [ ] `SESSION_COOKIE_SECURE = True`
- [ ] `CSRF_COOKIE_SECURE = True`
- [ ] `X_FRAME_OPTIONS = "DENY"`
- [ ] `SECURE_CONTENT_TYPE_NOSNIFF = True`
- [ ] Semua view sensitif menggunakan `@login_required`
- [ ] Object-level permission dicek (user hanya bisa akses data miliknya)
- [ ] File upload divalidasi tipe dan ukurannya
- [ ] Query menggunakan ORM — tidak ada raw SQL tanpa parameterisasi

---

## 16. Deployment Checklist (VPS)

```bash
# 1. Install dependencies
uv sync --no-dev

# 2. Collect static files
uv run python manage.py collectstatic --noinput

# 3. Run migrations
uv run python manage.py migrate

# 4. Check deployment
uv run python manage.py check --deploy

# 5. Gunicorn (production WSGI)
uv run gunicorn config.wsgi:application \
  --workers 4 \
  --bind 0.0.0.0:8000 \
  --log-level warning

# 6. Celery worker
uv run celery -A config worker -l INFO -Q default,high_priority

# 7. Celery beat (scheduler)
uv run celery -A config beat -l INFO --scheduler django_celery_beat.schedulers:DatabaseScheduler
```

---

## Referensi Cepat

| Kebutuhan | Tool |
|-----------|------|
| Dependency management | `uv add <pkg>` |
| Env variables | `django-environ` |
| HTMX integration | `django-htmx` |
| Redis cache | `django-redis` |
| S3/MinIO storage | `django-storages` + `boto3` |
| Celery scheduler | `django-celery-beat` |
| API (jika butuh) | `djangorestframework` |
| Auth SSO | `django-oauth-toolkit` |
| Debug toolbar | `django-debug-toolbar` (dev only) |

---

*Skill ini dirancang untuk stack: Django 5 + HTMX + PicoCSS + PostgreSQL + Redis + Celery + MinIO + uv. Sesuaikan jika stack berbeda.*
