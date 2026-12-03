# pytest-django: Konfigurasi

## pyproject.toml

```toml
[dependency-groups]
dev = [
    "pytest>=9",
    "pytest-django>=4.11",
    "pytest-cov>=7",
    "pytest-xdist>=3.6",
    "factory-boy>=3.3",
    "time-machine>=2.16",
]

[tool.pytest.ini_options]
DJANGO_SETTINGS_MODULE = "config.settings.test"
python_files = ["test_*.py"]
testpaths = ["tests"]
addopts = "-ra --strict-markers --strict-config"
markers = [
    "slow: test lambat (> 1 detik); lewati dengan -m 'not slow'",
    "integration: butuh layanan nyata (Redis, S3); tidak jalan di CI cepat",
]
filterwarnings = [
    "error::DeprecationWarning",
    "error::PendingDeprecationWarning",
    "ignore::DeprecationWarning:environ",   # paket pihak ketiga: tambah di sini, jangan matikan semuanya
]

[tool.coverage.run]
source = ["apps"]
branch = true
omit = ["*/migrations/*", "*/tests/*", "*/admin.py"]

[tool.coverage.report]
show_missing = true
skip_covered = true
# fail_under = <angka dari DoD proyek (qa-quality-gate), bukan dari skill ini>
```

- `--strict-markers`: marker yang salah ketik menjadi error, bukan diam-diam diabaikan. `--strict-config`: opsi konfigurasi yang salah ketik juga error.
- `filterwarnings` dengan `error::DeprecationWarning` menggagalkan test saat Django atau paket memakai API yang akan dihapus. Tambahkan pengecualian sempit per paket (`ignore::DeprecationWarning:environ`) hanya bila memang bukan kode proyek.
- `fail_under` sengaja tidak diisi di sini; angkanya milik proyek.

## config/settings/test.py

```python
# config/settings/test.py: cepat, terisolasi, tanpa layanan eksternal
import os

# base.py membaca variabel ini dengan env(...) tanpa default; isi nilai uji agar import tidak gagal
os.environ.setdefault("SECRET_KEY", "test-only-not-a-secret")
os.environ.setdefault("S3_BUCKET", "test")
os.environ.setdefault("S3_ENDPOINT_URL", "http://localhost:9000")
os.environ.setdefault("S3_ACCESS_KEY", "test")
os.environ.setdefault("S3_SECRET_KEY", "test")

from .base import *  # noqa: E402,F401,F403

DEBUG = False
ALLOWED_HOSTS = ["testserver", "localhost"]
SECURE_SSL_REDIRECT = False

PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]  # create_user 50x lebih cepat; HANYA untuk test

CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
MAILERS = {"default": {"BACKEND": "django.core.mail.backends.locmem.EmailBackend"}}
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.InMemoryStorage"},       # upload tidak menyentuh disk atau S3
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},  # tanpa manifest: tidak perlu collectstatic
}

CELERY_BROKER_URL = "memory://"
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True   # exception di task muncul di test, bukan ditelan
```

Mengapa setiap baris:

| Setelan | Alasan |
|---|---|
| `os.environ.setdefault(...)` sebelum `from .base import *` | `base.py` memanggil `env("SECRET_KEY")` dan variabel S3 tanpa default; tanpa nilai uji, import settings gagal di mesin CI |
| `MD5PasswordHasher` | hashing password produksi sengaja lambat; di test membuat `create_user` puluhan kali lebih lambat. **Jangan** pernah dipakai di luar test |
| `InMemoryStorage` | upload tidak menulis ke disk atau S3 |
| `StaticFilesStorage` | `ManifestStaticFilesStorage` memerlukan `collectstatic`; tanpa override, `{% static %}` di template melempar `ValueError: Missing staticfiles manifest entry` (teramati) |
| `MAILERS` locmem | email terkumpul di `mailoutbox`; backend lama `EMAIL_BACKEND` deprecated di Django 6.1 |
| `CELERY_TASK_ALWAYS_EAGER` + `EAGER_PROPAGATES` | task jalan sinkron di test; error task tidak ditelan |
| `SECURE_SSL_REDIRECT = False` | tanpa ini setiap request test dialihkan 301 ke HTTPS |

Database: pytest-django membuat DB `test_<nama>` dari `DATABASE_URL`. User database harus boleh `CREATE DATABASE`. Jangan mengarahkan test ke database production; nama `test_` hanya melindungi bila `DATABASE_URL` di CI benar.

## conftest.py dan Factory

```python
import pytest
from rest_framework.test import APIClient

from .factories import MembershipFactory, UserFactory


@pytest.fixture
def user(db):
    return UserFactory()


@pytest.fixture
def client_logged_in(client, user):
    client.force_login(user)  # tanpa melewati form login: cepat dan tidak bergantung pada hasher
    return client


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def org_membership(user):
    return MembershipFactory(user=user)


@pytest.fixture
def org(org_membership):
    return org_membership.org
```

```python
import factory
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password

from apps.articles.models import Article
from apps.datasets.models import Dataset
from apps.orgs.models import Membership, Organization


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = get_user_model()
        django_get_or_create = ("username",)

    username = factory.Sequence(lambda n: f"user{n}")
    # make_password langsung, bukan PostGenerationMethodCall: yang terakhir memicu DeprecationWarning (save ganda) di factory-boy 3.3
    password = factory.LazyFunction(lambda: make_password("kuda-terbang-88-biru"))


class OrganizationFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Organization

    name = factory.Faker("company")


class MembershipFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Membership

    user = factory.SubFactory(UserFactory)
    org = factory.SubFactory(OrganizationFactory)


class DatasetFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Dataset

    org = factory.SubFactory(OrganizationFactory)
    name = factory.Sequence(lambda n: f"dataset-{n:03d}")


class ArticleFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Article

    title = factory.Faker("sentence", nb_words=4)
```

- Gunakan `factory.LazyFunction(lambda: make_password(...))` untuk password. `factory.PostGenerationMethodCall("set_password", ...)` memicu `DeprecationWarning` (simpan ganda) di factory-boy 3.3 dan menggagalkan suite karena warning dijadikan error (teramati).
- `django_get_or_create = ("username",)` mencegah bentrok unik saat factory dipanggil ulang.
- `factory.Sequence` untuk nilai unik, `factory.Faker` untuk nilai bebas, `SubFactory` untuk relasi.
- `create_batch(n)` untuk data banyak; `build()` untuk objek tanpa DB (test aturan bisnis murni).

## CI (cuplikan)

```yaml
# .github/workflows/test.yml (cuplikan)
services:
  postgres:
    image: postgres:17-alpine
    env: { POSTGRES_PASSWORD: ci-only, POSTGRES_DB: app }
    options: >-
      --health-cmd "pg_isready -U postgres" --health-interval 5s --health-timeout 5s --health-retries 10
steps:
  - uses: astral-sh/setup-uv@v6        # pin ke versi/commit tetap sesuai kebijakan tim
  - run: uv sync --locked
  - run: uv run pytest -n auto --cov --cov-report=xml
    env:
      DATABASE_URL: postgres://postgres:ci-only@localhost:5432/app
      REDIS_URL: redis://localhost:6379/0
```

Password `ci-only` hanya untuk service container CI yang hilang setelah job; jangan memakai nilai itu di tempat lain. Satu job tambahan tanpa `--nomigrations`/`--reuse-db` untuk memastikan migrasi dari nol berjalan.

---
