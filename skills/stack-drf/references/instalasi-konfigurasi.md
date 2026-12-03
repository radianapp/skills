# Django REST Framework: Instalasi & Konfigurasi

## 2. Instalasi & Konfigurasi

```bash
uv add djangorestframework drf-spectacular
```

Kode di bawah diuji di Django 6.1.3 + DRF 3.18.3 + drf-spectacular 0.30.0 (16 test lolos).

```python
# config/settings/base.py
INSTALLED_APPS = [
    # ...
    "rest_framework",
    "rest_framework.authtoken",
    "drf_spectacular",
]

REST_FRAMEWORK = {
    # Token DULU: request tanpa kredensial dijawab 401 + WWW-Authenticate.
    # Bila SessionAuthentication di urutan pertama, jawabannya 403 tanpa header itu.
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.TokenAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],  # tanpa BrowsableAPI di production
    "DEFAULT_PARSER_CLASSES": ["rest_framework.parsers.JSONParser"],
    "DEFAULT_PAGINATION_CLASS": "apps.core.api.pagination.EnvelopePagination",
    "EXCEPTION_HANDLER": "apps.core.api.exceptions.envelope_exception_handler",
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {"anon": "30/min", "user": "300/min"},
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
}

SPECTACULAR_SETTINGS = {
    "TITLE": "Proj API",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "SERVE_PERMISSIONS": ["rest_framework.permissions.IsAdminUser"],  # skema tidak publik
}
```

Throttle memakai cache Django (Redis di production). Jika cache tidak dapat dijangkau, throttle gagal ikut error; pastikan `CACHES` benar (lihat `stack-django`).

> Throttle DRF **tidak** membatasi percobaan dengan token salah: `AuthenticationFailed` dijawab sebelum throttle dicek. Batasi `/api/` di Nginx (`limit_req`, contoh di `stack-django/references/docker.md`).

```bash
uv run python manage.py migrate   # setelah menambah rest_framework.authtoken
```

---

## 3. Struktur Folder: API di dalam App

```
apps/<nama_app>/
├── api/
│   ├── __init__.py
│   ├── serializers.py   # bentuk input/output
│   ├── views.py         # APIView/ViewSet tipis, memanggil service
│   └── urls.py          # urlpatterns untuk /api/v1/...
├── models/
├── services/
├── views/               # Django views biasa (HTMX, template)
└── urls.py
apps/core/api/
├── responses.py         # success_response, error_response, build_meta
├── exceptions.py        # envelope_exception_handler
├── pagination.py        # EnvelopePagination
└── permissions.py       # IsOrgMember
```

```python
# config/urls.py
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView

urlpatterns = [
    path("api/v1/", include([
        path("", include("apps.tokens.api.urls")),
        path("", include("apps.datasets.api.urls")),
    ])),
    path("api/schema/", SpectacularAPIView.as_view(), name="api-schema"),
]
```

---

## 4. Serializer

```python
# apps/datasets/api/serializers.py
from rest_framework import serializers
from apps.datasets.models import Dataset


class DatasetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dataset
        fields = ["id", "name", "published"]
        read_only_fields = ["id", "published"]  # org TIDAK ada di fields: diisi server dari request.org
```

### Aturan Serializer

- `fields` ditulis **eksplisit**; jangan `fields = "__all__"` dan jangan `exclude`: kolom baru di model tidak boleh otomatis terbuka ke API.
- Field kepemilikan (`org`, `owner`, `created_by`) tidak masuk `fields` yang bisa ditulis. Isi di `perform_create` dari `request.org`/`request.user`. Jika dikirim klien di body, diabaikan (ada test-nya).
- `read_only_fields` eksplisit; jangan mengandalkan `editable=False`.
- `ModelSerializer` untuk output yang mirror model; `Serializer` untuk input yang tidak mirror model.
- Validasi custom di `validate_<field>` atau `validate`.
- Tidak ada query DB di serializer selain yang disediakan field relasi; gunakan `select_related`/`prefetch_related` di queryset view.

---

## 5. APIView dan ViewSet

### APIView Tipis (operasi non-CRUD)

```python
# apps/tokens/api/views.py
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.api.responses import success_response
from apps.tokens.services import token_service
from .serializers import TokenSerializer


class TokenCreateView(APIView):
    @extend_schema(request=None, responses={201: TokenSerializer})
    def post(self, request):
        token = token_service.rotate_token(user=request.user)  # token lama dicabut
        return success_response(request, TokenSerializer(token).data, "Token berhasil dibuat.", status.HTTP_201_CREATED)


class TokenRevokeView(APIView):
    @extend_schema(request=None, responses={204: None})
    def delete(self, request):
        token_service.revoke_token(user=request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)  # 204: tanpa body, tanpa envelope
```

```python
# apps/tokens/services/token_service.py
from rest_framework.authtoken.models import Token


def rotate_token(*, user) -> Token:
    Token.objects.filter(user=user).delete()
    return Token.objects.create(user=user)


def revoke_token(*, user) -> None:
    Token.objects.filter(user=user).delete()
```

> Jangan `get_or_create` untuk membuat token: endpoint akan mengembalikan kunci lama yang sama setiap dipanggil, sehingga kunci "dibuat sekali" tidak pernah benar.

### ViewSet (CRUD penuh, resource jelas)

```python
# apps/datasets/api/views.py
from rest_framework import viewsets
from rest_framework.decorators import action

from apps.core.api.pagination import EnvelopePagination
from apps.core.api.permissions import IsOrgMember
from apps.core.api.responses import success_response
from apps.datasets.models import Dataset
from .serializers import DatasetSerializer


class DatasetViewSet(viewsets.ModelViewSet):
    serializer_class = DatasetSerializer
    permission_classes = [IsOrgMember]       # menolak anonim, mengisi request.org
    pagination_class = EnvelopePagination

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):   # drf-spectacular membangun skema tanpa request.org
            return Dataset.objects.none()
        return Dataset.objects.filter(org=self.request.org).order_by("name", "id")  # urutan wajib untuk pagination

    def perform_create(self, serializer):
        serializer.save(org=self.request.org)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)      # gagal -> handler -> 422 ber-envelope
        self.perform_create(serializer)
        return success_response(request, serializer.data, "Dataset dibuat.", 201)

    def retrieve(self, request, *args, **kwargs):
        return success_response(request, self.get_serializer(self.get_object()).data)

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=kwargs.pop("partial", False))
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return success_response(request, serializer.data, "Dataset diperbarui.")

    @action(detail=True, methods=["post"])
    def publish(self, request, pk=None):
        dataset = self.get_object()   # get_object memakai get_queryset: org lain -> 404
        dataset.published = True
        dataset.save(update_fields=["published"])
        return success_response(request, self.get_serializer(dataset).data, "Dataset dipublikasikan.")
```

Catatan: `ModelViewSet.update` dan `partial_update` memakai method `update` di atas (`partial_update` memanggil `update(partial=True)`), jadi satu implementasi cukup. Untuk logika bisnis di luar CRUD sederhana, panggil service dari `perform_create`/action, bukan menulis logika di view.

---
