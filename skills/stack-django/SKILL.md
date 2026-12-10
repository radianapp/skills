---
name: stack-django
description: >-
  Panduan Django 6 untuk aplikasi web server-rendered: struktur project dan app (folder per objek), abstract base model, view dengan pola HTMX dan template partials, service dan selector layer, form, URL, settings berlapis per environment development, staging, dan production (STORAGES, CSP bawaan, MAILERS), keamanan, isolasi multi-tenant, upgrade dari Django 5.2, dan deploy dengan Docker Compose atau bare-metal. Pakai saat membuat atau mengubah kode Django (model, view, form, URL, settings, app baru), menyiapkan Dockerfile/compose untuk project Django, upgrade ke Django 6, atau meninjau struktur project Django. Bukan untuk endpoint REST (pakai stack-drf) atau background task (stack-celery).
metadata:
  version: "3.2.0"
  status: active
  domain: stack
  type: knowledge
  phase: build
  roles: "developer, architect"
  tags: "django, django-6, python, service-layer, htmx, template-partials, csp, docker, docker-compose, project-structure, multi-tenant"
  inputs: "project Django dan fitur yang dikerjakan"
  outputs: "kode Django sesuai pola, dengan test; Dockerfile dan compose.yaml bila diminta"
  dependencies: "Django 6.x (target 6.2 LTS, rilis April 2027; sementara 6.1), Python 3.12+, PostgreSQL 16+, uv"
  limitations: "Spesifik Django server-rendered; API REST di stack-drf, task di stack-celery, hardening server di ops-deploy-vps"
  example: "Tambahkan app articles dengan model, service layer, view HTMX, dan siapkan deploy Docker Compose"
  last-reviewed: "2026-12-09"
---
# Django 6

> **Cara memakai**: prinsip dan checklist di file ini selalu berlaku. Detail per topik ada di `references/` (lihat tabel Panduan Detail); baca hanya bagian yang sedang dikerjakan. Konvensi proyek (`AGENTS.md`, `CLAUDE.md`, ADR) menang jika berbeda dengan skill ini.

## Versi Target

| Hal | Nilai |
|---|---|
| Django | **6.2 LTS** (rilis April 2027, didukung sampai April 2030). Sampai 6.2 rilis, pakai rilis terbaru 6.1.x. Batas di `pyproject.toml`: `"django>=6.1,<6.3"` |
| Python | 3.12, 3.13, atau 3.14 (irisan yang didukung 6.1 dan 6.2) |
| PostgreSQL | 16+ (6.1 menerima 15, 6.2 butuh 16) |
| Django 5.2 LTS | Didukung sampai April 2028. Project lama pindah ke 6.x lewat `references/upgrade-django-6.md` |

Sebelum menaikkan versi Django, cek setiap paket pihak ketiga mendukung versi itu (batas `Django<...` di metadata paket). Contoh nyata per Desember 2026: `django-celery-beat` 2.9.0 masih membatasi `Django<6.1`. Jangan memaksa install dengan override; pilih alternatif atau tunda upgrade.

## 1. Prinsip Utama (Selalu Aktif)

1. **Explicitness over magic**: tulis kode yang jelas, bukan yang pintar.
2. **Fat models, thin views**: logika bisnis di model atau service layer, bukan di view.
3. **Service layer**: operasi lintas model atau logika kompleks masuk `services.py`.
4. **Fail fast**: validasi input sedini mungkin (form), bukan di tengah view.
5. **Django conventions first**: pakai fitur bawaan sebelum paket tambahan. Django 6 sudah punya CSP, template partials, Redis cache, dan `django.tasks`.
6. **Security by default**: CSRF, permission check, CSP, dan validasi input adalah default.
7. **uv untuk dependency**: `uv add <paket>`, commit `uv.lock`, install di server/container dengan `uv sync --locked`.

## Panduan Detail

| File | Bagian | Baca saat |
|---|---|---|
| `references/struktur-project.md` | 2. Struktur project; 2.1 Folder per objek; 3. Models; 4. Views | membuat app, model, atau view |
| `references/service-selector-layer.md` | 5. Service & selector; 6. Forms; 7. URLs; 8. Templates (HTMX, partials, CSP); 9. Background task | menulis logika bisnis, form, template, task |
| `references/settings.md` | 10. Settings (development, staging, production); 11. Custom user; 13. Performance; 14. Testing; 15. Management commands; 17. Multi-tenant & SSO | mengubah settings, query, test |
| `references/docker.md` | Dockerfile, compose.yaml, Nginx, alur deploy, backup, rollback | deploy dengan Docker / Docker Compose |
| `references/upgrade-django-6.md` | Perubahan 5.2 ke 6.0, 6.1, 6.2; langkah upgrade | upgrade project lama |

## Fitur Django 6 yang Dipakai Skill Ini

| Fitur | Versi | Ganti apa |
|---|---|---|
| `SECURE_CSP` + `ContentSecurityPolicyMiddleware` | 6.0 | paket `django-csp` |
| Template partials (`{% partialdef %}`, `"tpl.html#nama"`) | 6.0 | file fragment `_item.html` terpisah (masih boleh untuk fragment bersama) |
| `django.tasks` (`@task`, `TASKS`) | 6.0 | belum mengganti Celery: Django tidak menyertakan worker, backend bawaan hanya untuk dev/test |
| `STORAGES` | 4.2 (setting lama dihapus di 5.1) | `DEFAULT_FILE_STORAGE`, `STATICFILES_STORAGE` |
| `MAILERS` | 6.1 | `EMAIL_BACKEND` dan `EMAIL_*` (deprecated) |
| Fetch mode `FETCH_PEERS` | 6.1 | sebagian `select_related` manual di loop |
| `on_delete=models.DB_CASCADE` | 6.1 | cascade di level database, tanpa signal |
| `django.core.cache.backends.redis.RedisCache` | 4.0 | paket `django-redis` (kecuali butuh fitur khususnya) |

## Environment Settings

Settings dipecah menjadi `base.py` plus tiga environment: `development`, `staging`, `production`, dipilih lewat `DJANGO_SETTINGS_MODULE`. Staging adalah turunan production (hardening sama, tapi database, bucket, secret, dan email terpisah), bukan turunan development, supaya masalah `DEBUG=False`/HTTPS/CSP tertangkap sebelum rilis. Default `manage.py`/wsgi tetap production. Detail dan contoh kode di `references/settings.md`.

Environment (secret, URL database, dst.) selalu dibaca dari file **`.env`** di root project, tidak di-commit. Setiap project **wajib** punya **`.env.sample`** yang di-commit: contoh semua variabel dengan nilai placeholder, diperbarui bersamaan dengan setiap variabel baru di kode. Agent hanya menulis `.env.sample`, tidak membaca atau membuat `.env` berisi nilai asli.

## 12. Security Checklist

- [ ] `DEBUG = False`, `SECRET_KEY` dari environment (`.env`), `ALLOWED_HOSTS` dan `CSRF_TRUSTED_ORIGINS` diisi
- [ ] `.env` ada di `.gitignore`; `.env.sample` ada, di-commit, lengkap, tanpa nilai rahasia
- [ ] `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE` = `True`; `SECURE_HSTS_SECONDS` diisi
- [ ] `SECURE_PROXY_SSL_HEADER` hanya dipasang bila proxy di depan **selalu menimpa** `X-Forwarded-Proto`
- [ ] `SECURE_CSP` aktif dengan nonce; tidak ada `'unsafe-inline'` atau `'unsafe-eval'`; HTMX/JS disajikan dari static lokal, bukan CDN tanpa SRI
- [ ] Semua view sensitif memakai `@login_required` / `LoginRequiredMixin`, dan objek dicek kepemilikannya
- [ ] Upload divalidasi tipe dan ukurannya; query lewat ORM atau SQL berparameter
- [ ] `manage.py check --deploy` bersih (kecuali `W021` HSTS preload yang memang disengaja)

## 16. Deployment

Dua jalur, pilih salah satu per project dan tulis di README/ADR:

| Jalur | Pakai saat | Panduan |
|---|---|---|
| **Docker Compose** (disarankan untuk project baru) | Ingin dev dan prod identik, multi-service (web, worker, beat, db, redis), mudah pindah VPS | `references/docker.md` |
| **Bare-metal + systemd** | Server sudah ada dengan pola systemd, atau tim belum memakai Docker | skill `ops-deploy-vps` |

Urutan wajib di kedua jalur:

1. Build dari `uv.lock` (`uv sync --locked --no-dev`).
2. `migrate --noinput` **sekali** per deploy, sebelum proses web versi baru menerima traffic. Jangan taruh `migrate` di command web yang punya banyak replika.
3. `collectstatic --noinput`.
4. `check --deploy`.
5. Jalankan gunicorn, celery worker, celery beat (beat hanya **satu** instance).
6. Cek `/health/` lalu halaman utama.

Agent menyiapkan file dan perintah; perintah di server (`docker compose up`, `sudo`, `systemctl`) dijalankan oleh user.

## Referensi Cepat

| Kebutuhan | Tool |
|---|---|
| Dependency | `uv add <pkg>`, `uv sync --locked` |
| Env variables | `django-environ`; nilai di `.env`, contoh wajib di `.env.sample` |
| HTMX | `django-htmx` (`request.htmx`, `retarget`, `reswap`) |
| Cache Redis | `django.core.cache.backends.redis.RedisCache` (bawaan) |
| S3/MinIO storage | `django-storages[s3]` dengan `STORAGES` |
| CSP | `SECURE_CSP` (bawaan Django 6) |
| Jadwal Celery | `CELERY_BEAT_SCHEDULE` di settings; `django-celery-beat` hanya bila sudah mendukung versi Django yang dipakai |
| API | `djangorestframework` (skill `stack-drf`) |
| Debug toolbar | `django-debug-toolbar` (dev saja) |
| Container | `references/docker.md` |

---

*Stack: Django 6 + HTMX + PicoCSS + PostgreSQL + Redis + Celery + S3/MinIO + uv, deploy Docker Compose atau systemd. Sesuaikan jika stack berbeda.*
