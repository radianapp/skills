# Django: Settings

## 10. Settings

### Pattern Split Settings

```python
# config/settings/base.py — Tidak ada secret apapun di sini
from pathlib import Path
import environ

BASE_DIR = Path(__file__).resolve().parent.parent.parent
env = environ.Env()

# Baca .env file
environ.Env.read_env(BASE_DIR / ".env")

SECRET_KEY = env("SECRET_KEY")
DEBUG = env.bool("DEBUG", default=False)
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=[])

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    # ...
    "django_htmx",          # HTMX integration
    "apps.core",
    "apps.accounts",
]

# Database
DATABASES = {
    "default": env.db("DATABASE_URL", default="postgres://localhost/mydb")
}

# Redis
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": env("REDIS_URL", default="redis://localhost:6379/0"),
    }
}

# Celery
CELERY_BROKER_URL = env("REDIS_URL")
CELERY_RESULT_BACKEND = env("REDIS_URL")
CELERY_TASK_SERIALIZER = "json"

# MinIO / S3
DEFAULT_FILE_STORAGE = "storages.backends.s3boto3.S3Boto3Storage"
AWS_ACCESS_KEY_ID = env("MINIO_ACCESS_KEY")
AWS_SECRET_ACCESS_KEY = env("MINIO_SECRET_KEY")
AWS_STORAGE_BUCKET_NAME = env("MINIO_BUCKET")
AWS_S3_ENDPOINT_URL = env("MINIO_ENDPOINT")
```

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
from django.test import TestCase
from django.contrib.auth import get_user_model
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
        with self.assertRaises(Exception):
            ArticleService.create(
                user=self.user,
                data={"title": "Hi", "content": "Isi"},
            )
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
    organization = models.ForeignKey("accounts.Organization", on_delete=models.CASCADE)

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

