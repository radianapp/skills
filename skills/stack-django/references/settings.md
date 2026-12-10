# Django: Settings

## 10. Settings

### Pola Split Settings

Tiga environment: **development** (laptop developer), **staging** (uji akhir sebelum rilis, meniru production), **production** (pengguna sungguhan).

```
config/settings/
├── __init__.py
├── base.py          # semua environment; tanpa secret
├── development.py   # DEBUG=True, tool dev, storage dan email lokal
├── staging.py       # turunan production: hardening sama, tapi data, secret, dan email terpisah
└── production.py    # hardening HTTPS, logging ke stdout
```

| Environment | `DJANGO_SETTINGS_MODULE` | `DEBUG` | HTTPS & cookie secure | Data dan layanan |
|---|---|---|---|---|
| development | `config.settings.development` | `True` | tidak wajib | DB lokal, storage di disk, email ke console |
| staging | `config.settings.staging` | `False` | ya, sama dengan production | DB, bucket, dan secret **sendiri**; email tidak keluar ke pengguna nyata |
| production | `config.settings.production` | `False` | ya | data nyata |

Aturan pemilihan:

- `manage.py`, `wsgi.py`, `asgi.py`, dan `config/celery.py` memakai default `config.settings.production`; developer set `DJANGO_SETTINGS_MODULE=config.settings.development` di `.env` lokal, server staging set `config.settings.staging`. Lupa set variabel lebih aman jatuh ke production (gagal keras karena `SECRET_KEY` wajib) daripada jatuh ke `DEBUG=True`.
- Staging dibuat sebagai turunan production, bukan turunan development. Tujuannya staging menangkap masalah yang hanya muncul dengan `DEBUG=False`, HTTPS, CSP, dan `ManifestStaticFilesStorage`. Hanya hal yang memang harus beda yang ditimpa.
- Jangan membuat cabang `if ENVIRONMENT == "staging"` di `base.py`. Perbedaan environment hidup di file environment-nya, supaya mudah dibaca dan dites.
- Secret, database, bucket, dan broker staging tidak boleh sama dengan production. Staging yang menunjuk ke data production adalah insiden menunggu terjadi (email ke pelanggan nyata, data tertimpa).

### File .env dan .env.sample

Environment project dibaca dari file `.env` di root project (lewat `django-environ`, lihat `base.py` di bawah). Di samping itu **wajib** ada `.env.sample`: contoh isi `.env` yang di-commit, supaya developer baru dan server baru tahu variabel apa yang harus diisi.

- `.env` berisi nilai asli, **tidak di-commit**: masukkan `.env` ke `.gitignore` dan `.dockerignore`. `.env.sample` di-commit (di `.gitignore` tulis `!.env.sample` bila ada pola `.env.*`).
- `.env.sample` memuat **setiap** variabel yang dibaca kode (`env("...")`, `env.bool(...)`, dst.), diberi komentar singkat, dengan nilai contoh yang aman: placeholder seperti `ganti-dengan-nilai-acak`, atau default dev yang tidak rahasia. Jangan pernah menyalin nilai asli dari `.env` ke `.env.sample`.
- Tambah variabel baru di kode berarti tambah barisnya di `.env.sample` pada perubahan yang sama. Review menolak perubahan yang menambah `env("X")` tanpa baris `X` di `.env.sample`.
- Setup: `cp .env.sample .env`, lalu isi nilai asli. Satu `.env` per mesin/environment; staging dan production punya `.env` masing-masing (lihat aturan di atas).
- Agent hanya membuat dan mengedit `.env.sample`. Agent tidak membaca, mencetak, atau membuat `.env` berisi nilai asli.
- Tes sederhana yang menjaga keduanya sinkron: parse `.env.sample` dan pastikan setiap kunci yang dibaca `base.py` ada di sana.

Contoh `.env.sample` untuk development:

```
# Salin ke .env lalu isi. Jangan commit .env.
DJANGO_SETTINGS_MODULE=config.settings.development
DEBUG=True
SECRET_KEY=ganti-dengan-nilai-acak-panjang
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=postgres://app:app@localhost:5432/app
```

### base.py (diuji di Django 6.1)

```python
# config/settings/base.py: tidak ada secret di sini; semua dari environment
from pathlib import Path

import environ
from django.utils.csp import CSP

BASE_DIR = Path(__file__).resolve().parent.parent.parent
env = environ.Env()
environ.Env.read_env(BASE_DIR / ".env")  # dilewati bila file tidak ada (mis. di container)

SECRET_KEY = env("SECRET_KEY")
DEBUG = env.bool("DEBUG", default=False)
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=[])

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django_htmx",
    "apps.core",
    "apps.accounts",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.csp.ContentSecurityPolicyMiddleware",  # Django 6.0+
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "django_htmx.middleware.HtmxMiddleware",
]

TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [BASE_DIR / "templates"],
    "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
        "django.template.context_processors.csp",  # nonce untuk {% csp_nonce_attr %}
    ]},
}]

DATABASES = {"default": env.db("DATABASE_URL")}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"  # default Django 6.0+, tetap ditulis eksplisit

# Cache: backend Redis bawaan Django, tanpa paket tambahan
CACHES = {"default": {
    "BACKEND": "django.core.cache.backends.redis.RedisCache",
    "LOCATION": env("REDIS_URL", default="redis://localhost:6379/0"),
}}

# Static & media: STORAGES (DEFAULT_FILE_STORAGE dan STATICFILES_STORAGE sudah dihapus sejak Django 5.1)
STATIC_URL = "static/"
STATIC_ROOT = env.path("STATIC_ROOT", default=BASE_DIR / "staticfiles")
STATICFILES_DIRS = [BASE_DIR / "static"]
STORAGES = {
    "default": {  # media ke S3/MinIO
        "BACKEND": "storages.backends.s3.S3Storage",
        "OPTIONS": {
            "bucket_name": env("S3_BUCKET"),
            "endpoint_url": env("S3_ENDPOINT_URL"),   # mis. https://minio.example.com
            "access_key": env("S3_ACCESS_KEY"),
            "secret_key": env("S3_SECRET_KEY"),
            "file_overwrite": False,
            "querystring_auth": True,                 # URL bertanda tangan; bucket tidak publik
        },
    },
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.ManifestStaticFilesStorage"},
}

# Content Security Policy bawaan (Django 6.0+)
SECURE_CSP = {
    "default-src": [CSP.SELF],
    "script-src": [CSP.SELF, CSP.NONCE],
    "style-src": [CSP.SELF, CSP.NONCE],
    "img-src": [CSP.SELF, "data:"],
    "frame-ancestors": [CSP.NONE],
}

# Email: MAILERS (Django 6.1+) menggantikan EMAIL_BACKEND dan EMAIL_* yang deprecated
MAILERS = {"default": {
    "BACKEND": "django.core.mail.backends.smtp.EmailBackend",
    "OPTIONS": {
        "host": env("SMTP_HOST", default="localhost"),
        "port": env.int("SMTP_PORT", default=587),
        "username": env("SMTP_USER", default=""),
        "password": env("SMTP_PASSWORD", default=""),
        "use_tls": True,
    },
}}

# Celery
CELERY_BROKER_URL = env("REDIS_URL", default="redis://localhost:6379/0")
CELERY_TASK_SERIALIZER = "json"
CELERY_BEAT_SCHEDULE = {}  # jadwal di kode; lihat bagian 9 di service-selector-layer.md

LANGUAGE_CODE = "id"
TIME_ZONE = "Asia/Jakarta"
USE_TZ = True
```

Untuk development tanpa S3, timpa di `development.py`:

```python
from .base import *  # noqa: F401,F403

ENVIRONMENT = "development"
DEBUG = True

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"
MAILERS = {"default": {"BACKEND": "django.core.mail.backends.console.EmailBackend"}}
```

### production.py

```python
from .base import *  # noqa: F401,F403
from .base import env

ENVIRONMENT = "production"
DEBUG = False
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")  # hanya bila Nginx selalu menimpa header ini
SECURE_SSL_REDIRECT = env.bool("SECURE_SSL_REDIRECT", default=True)
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=[])
SECURE_HSTS_SECONDS = env.int("SECURE_HSTS_SECONDS", default=31536000)
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},  # stdout: dibaca journald / docker logs
    "root": {"handlers": ["console"], "level": env("LOG_LEVEL", default="INFO")},
}
```

### staging.py

```python
# config/settings/staging.py: meniru production, bedanya hanya yang disengaja
from .production import *  # noqa: F401,F403
from .production import env

ENVIRONMENT = "staging"  # label untuk log, monitoring, dan banner di template

# Email jangan sampai ke pengguna nyata: kirim ke satu inbox uji (mis. Mailpit/Mailtrap) lewat SMTP_HOST staging,
# atau tampung di log bila belum ada inbox uji
MAILERS = {"default": {"BACKEND": "django.core.mail.backends.console.EmailBackend"}}

# Log lebih rinci daripada production
LOGGING["root"]["level"] = env("LOG_LEVEL", default="DEBUG")  # noqa: F405

# HSTS pendek: salah konfigurasi di domain staging tidak mengunci browser berbulan-bulan
SECURE_HSTS_SECONDS = env.int("SECURE_HSTS_SECONDS", default=300)
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
```

Yang **tidak** ditimpa: `DEBUG = False`, `SECURE_SSL_REDIRECT`, cookie secure, dan CSP. Itu justru alasan staging ada. Tambahkan `X-Robots-Tag: noindex` di Nginx staging (atau HTTP Basic Auth) agar mesin pencari tidak mengindeksnya. Tulis `ENVIRONMENT = "production"` di `production.py` dan `"development"` di `development.py` agar nilainya selalu terisi; baca lewat `settings.ENVIRONMENT`, bukan dengan membandingkan nama modul settings.

Tes kecil agar ketiganya tidak rusak diam-diam (staging tidak boleh longgar):

```python
# tests/test_settings.py
import importlib

from django.test import SimpleTestCase


class EnvironmentSettingsTest(SimpleTestCase):
    def load(self, name):
        return importlib.import_module(f"config.settings.{name}")

    def test_staging_mirrors_production_hardening(self):
        staging, prod = self.load("staging"), self.load("production")
        self.assertFalse(staging.DEBUG)
        self.assertTrue(staging.SESSION_COOKIE_SECURE and staging.CSRF_COOKIE_SECURE)
        self.assertEqual(staging.SECURE_CSP, prod.SECURE_CSP)

    def test_environment_labels(self):
        for name in ("development", "staging", "production"):
            self.assertEqual(self.load(name).ENVIRONMENT, name)
```

Jalankan dengan secret uji terisi (`SECRET_KEY`, `DATABASE_URL`, `S3_*` di environment CI), sebab `base.py` membacanya saat diimpor.

Mulai dengan `SECURE_CSP_REPORT_ONLY` (isi sama) di project lama, cek pelanggaran di console browser, lalu pindah ke `SECURE_CSP`.

### Health Check

```python
# apps/core/views.py
from django.db import connection
from django.http import JsonResponse


def health(request):
    """Dipakai Nginx, Docker healthcheck, dan monitoring: cek koneksi database."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    return JsonResponse({"status": "ok"})
```

Daftarkan di `config/urls.py` sebagai `path("health/", health, name="health")`. Jangan tampilkan versi, hostname, atau detail error.

---

## 11. Custom User Model

**WAJIB** dibuat di awal project — tidak bisa diubah setelah ada migrasi.

```python
# apps/accounts/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models
import uuid

class User(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    # Tambah field custom di sini
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)

    class Meta:
        verbose_name = "User"

# config/settings/base.py
AUTH_USER_MODEL = "accounts.User"
```

---

## 13. Performance Patterns

### Query Optimization

```python
# ❌ Hindari: N+1 query
articles = Article.objects.all()
for a in articles:
    print(a.author.username)  # Query baru per iterasi

# ✅ Gunakan: select_related (FK/OneToOne)
articles = Article.objects.select_related("author").all()

# ✅ Gunakan: prefetch_related (M2M / reverse FK)
articles = Article.objects.prefetch_related("tags").all()

# ✅ Gunakan: only() untuk field yang dibutuhkan saja
articles = Article.objects.only("id", "title", "created_at")

# ✅ Gunakan: values() untuk aggregasi/export
data = Article.objects.values("status").annotate(count=Count("id"))
```

> `select_related()` **tanpa argumen** deprecated di Django 6.1. Selalu sebut relasinya: `select_related("author")`.

### Fetch Mode (Django 6.1+)

```python
from django.db import models

# FETCH_PEERS: saat satu objek memuat relasi yang belum di-load, Django memuatnya
# untuk semua objek dari queryset yang sama dalam satu query (mencegah N+1 tak sengaja)
articles = Article.objects.fetch_mode(models.FETCH_PEERS)

# FETCH_RAISE: lempar error bila ada lazy load; pakai di test untuk menangkap N+1
articles = Article.objects.fetch_mode(models.FETCH_RAISE).select_related("author")
```

`FETCH_PEERS` adalah jaring pengaman, bukan pengganti `select_related`/`prefetch_related` di selector yang sudah tahu relasi apa yang dibutuhkan.

### Caching Pattern

```python
from django.core.cache import cache

def get_article_stats(article_id):
    cache_key = f"article:stats:{article_id}"
    stats = cache.get(cache_key)
    if stats is None:
        stats = Article.objects.filter(pk=article_id).aggregate(...)
        cache.set(cache_key, stats, timeout=300)  # 5 menit
    return stats
```

---

## 14. Testing

```python
# tests/test_services.py
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from apps.articles.services import ArticleService

User = get_user_model()

class ArticleServiceTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpass123",
        )

    def test_create_article_success(self):
        article = ArticleService.create(
            user=self.user,
            data={"title": "Test Article", "content": "Isi artikel"},
        )
        self.assertEqual(article.author, self.user)
        self.assertEqual(article.title, "Test Article")

    def test_create_article_short_title_fails(self):
        # Tangkap exception yang spesifik; assertRaises(Exception) ikut lolos saat ada bug lain (TypeError, KeyError)
        with self.assertRaises(ValidationError) as ctx:
            ArticleService.create(
                user=self.user,
                data={"title": "Hi", "content": "Isi"},
            )
        self.assertIn("title", ctx.exception.message_dict)
```

### Test View HTMX

```python
from django.test import TestCase
from django.urls import reverse


class ArticleViewTest(TestCase):
    def test_htmx_create_returns_partial(self):
        r = self.client.post(reverse("articles:create"), {"title": "Judul panjang"}, headers={"HX-Request": "true"})
        self.assertEqual(r.status_code, 200)
        self.assertNotContains(r, "<html")          # hanya partial, bukan halaman penuh

    def test_htmx_invalid_returns_422_retargeted(self):
        r = self.client.post(reverse("articles:create"), {"title": "Hi"}, headers={"HX-Request": "true"})
        self.assertEqual(r.status_code, 422)
        self.assertEqual(r.headers["HX-Retarget"], "#article-form")

    def test_csp_header_has_nonce(self):
        r = self.client.get(reverse("articles:list"))
        self.assertIn("'nonce-", r.headers["Content-Security-Policy"])
```

### Jalankan Test

```bash
# Semua test
uv run python manage.py test

# App spesifik
uv run python manage.py test apps.articles

# Dengan coverage
uv run coverage run manage.py test && uv run coverage report
```

---

## 15. Management Commands

```python
# apps/core/management/commands/seed_data.py
from django.core.management.base import BaseCommand

class Command(BaseCommand):
    help = "Seed database dengan data awal"

    def add_arguments(self, parser):
        parser.add_argument("--count", type=int, default=10)

    def handle(self, *args, **options):
        count = options["count"]
        self.stdout.write(f"Membuat {count} artikel...")
        # ...
        self.stdout.write(self.style.SUCCESS(f"Selesai: {count} artikel dibuat."))
```

```bash
uv run python manage.py seed_data --count 50
```

---

## 17. Pola Arsitektur Tambahan

### Multi-Tenant (Tenant per Schema / Row-level)

Untuk produk SaaS, gunakan row-level tenancy:
```python
class TenantScopedModel(TimeStampedModel):
    # PROTECT: organisasi tidak bisa terhapus selama masih punya data; hapus tenant lewat service khusus
    organization = models.ForeignKey("accounts.Organization", on_delete=models.PROTECT)

    class Meta:
        abstract = True
```

Selalu filter queryset berdasarkan organization:
```python
# ✅
Article.objects.filter(organization=request.user.organization)
# ❌ TIDAK PERNAH
Article.objects.all()  # Data bocor antar tenant!
```

### Integrasi SSO

Untuk autentikasi via SSO organisasi (OIDC/SAML), gunakan backend autentikasi khusus:
```python
# Gunakan custom authentication backend
AUTHENTICATION_BACKENDS = [
    "apps.accounts.backends.OrgSSOBackend",
    "django.contrib.auth.backends.ModelBackend",
]
```

---

