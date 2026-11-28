# Django REST Framework: Instalasi & Konfigurasi

## 2. Instalasi & Konfigurasi

```bash
uv add djangorestframework
```

```python
# config/settings/base.py

INSTALLED_APPS = [
    # ...
    "rest_framework",
    "rest_framework.authtoken",
]

REST_FRAMEWORK = {
    # Token auth untuk API; session auth untuk Django admin + UI
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.TokenAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ],
    # Default: semua endpoint butuh auth — override per-view jika perlu publik
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    # Format respons default JSON
    "DEFAULT_RENDERER_CLASSES": [
        "rest_framework.renderers.JSONRenderer",
    ],
    # Paginasi default — override per-view jika tidak butuh
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.LimitOffsetPagination",
    "PAGE_SIZE": 20,
}
```

```bash
# Setelah tambah rest_framework.authtoken ke INSTALLED_APPS
uv run python manage.py migrate
```

---

## 3. Struktur Folder — API di dalam App

Endpoint API untuk sebuah app Django diletakkan dalam subfolder `api/` di dalam app tersebut:

```
apps/<nama_app>/
├── api/
│   ├── __init__.py
│   ├── serializers.py   ← input/output shape
│   ├── views.py         ← APIView/ViewSet, tipis — panggil service
│   └── urls.py          ← urlpatterns untuk prefix /api/v1/...
├── models/
├── services/
├── views/               ← Django views biasa (HTMX, template)
└── urls.py              ← URL untuk Django views
```

URL root:
```python
# config/urls.py
urlpatterns = [
    # ...
    path("api/v1/", include("apps.<app>.api.urls")),
]
```

---

## 4. Serializer

### Pola Standar

```python
# apps/tokens/api/serializers.py
from rest_framework import serializers
from rest_framework.authtoken.models import Token


class TokenSerializer(serializers.ModelSerializer):
    """
    TUJUAN: Representasi token API untuk response.

    DIPANGGIL DARI: api/views.py (TokenView)
    DEPENDENSI: Token (rest_framework.authtoken)
    """

    class Meta:
        model = Token
        fields = ["key", "created"]
        read_only_fields = ["key", "created"]
```

### Input Serializer (validasi request body)

```python
class CreateTokenInputSerializer(serializers.Serializer):
    """Input untuk buat token — tidak butuh field, cukup user auth."""
    pass  # Validasi lewat authentication class


class RevokeTokenInputSerializer(serializers.Serializer):
    """Input untuk revoke token."""
    key = serializers.CharField(max_length=40)
```

### Aturan Serializer

- `ModelSerializer` untuk output resource yang mirror model
- `Serializer` (bukan `ModelSerializer`) untuk input yang tidak langsung mirror model
- `read_only_fields` wajib didefinisikan eksplisit — jangan andalkan `editable=False` dari model
- Validasi custom di method `validate_<field>` atau `validate` (cross-field)
- Jangan lakukan DB query di dalam serializer — serializer hanya validasi shape + type

---

## 5. APIView

### Pola Standar — APIView Tipis

```python
# apps/tokens/api/views.py
# Contoh: token API personal

from rest_framework import status
from rest_framework.views import APIView

from apps.core.api.responses import error_response, success_response
from apps.tokens.services import token_service
from apps.tokens.api.serializers import TokenSerializer


class TokenCreateView(APIView):
    """
    TUJUAN: Buat token API baru untuk user yang sedang login.

    ALUR:
      1. Ambil atau buat token via service layer.
      2. Return token dalam envelope standar.

    US: US-xxx — Token API personal
    DIPANGGIL DARI: api/urls.py
    DEPENDENSI: token_service, TokenSerializer, success_response
    """

    def post(self, request):
        token = token_service.get_or_create_token(user=request.user)
        return success_response(
            data=TokenSerializer(token).data,
            message="Token berhasil dibuat.",
            status_code=status.HTTP_201_CREATED,
        )


class TokenRevokeView(APIView):
    """
    TUJUAN: Hapus (revoke) token API user yang sedang login.

    US: US-xxx — Token API personal
    """

    def delete(self, request):
        token_service.revoke_token(user=request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)  # 204 — no body
```

### ViewSet — Kapan Digunakan

Gunakan `ViewSet` / `ModelViewSet` **hanya jika** endpoint adalah CRUD penuh dan resource-nya jelas. Untuk operasi non-CRUD (buat token, revoke, action spesifik) → `APIView` lebih eksplisit.

```python
# Contoh ViewSet untuk resource CRUD standar (Fase 4+)
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

class DatasetViewSet(viewsets.ModelViewSet):
    serializer_class = DatasetSerializer

    def get_queryset(self):
        # WAJIB: scope ke org aktif
        return Dataset.objects.filter(org=self.request.org)

    @action(detail=True, methods=["post"])
    def publish(self, request, pk=None):
        dataset = self.get_object()
        dataset_service.publish(dataset=dataset, actor=request.user)
        return Response({"status": "published"})
```

---

