# DRF + drf-spectacular

Diuji dengan Django 6.1.3, DRF 3.18.3, drf-spectacular 0.30.0, drf-spectacular-sidecar 2026.10.1,
openapi-schema-validator 0.9.0, dan envelope dari skill `stack-drf` (helper `success_response`,
`envelope_exception_handler`, `EnvelopePagination`). drf-spectacular membangkitkan OpenAPI
**3.0.3** secara bawaan (`OAS_VERSION` untuk mengubahnya).

## 1. Setting

```bash
uv add drf-spectacular drf-spectacular-sidecar openapi-spec-validator openapi-schema-validator
```

```python
# settings/base.py
INSTALLED_APPS += ["drf_spectacular", "drf_spectacular_sidecar"]
REST_FRAMEWORK = {
    # ... autentikasi, EXCEPTION_HANDLER, DEFAULT_PAGINATION_CLASS dari stack-drf
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
}
SPECTACULAR_SETTINGS = {
    "TITLE": "Proj API",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "SERVE_PERMISSIONS": ["rest_framework.permissions.IsAdminUser"],          # tidak publik
    "SERVE_AUTHENTICATION": ["rest_framework.authentication.SessionAuthentication"],  # admin login di browser
    "SWAGGER_UI_DIST": "SIDECAR",           # aset dari static, bukan CDN
    "SWAGGER_UI_FAVICON_HREF": "SIDECAR",
    "REDOC_DIST": "SIDECAR",
}
```

```python
# config/urls.py
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerSplitView

urlpatterns += [
    path("api/schema/", SpectacularAPIView.as_view(), name="api-schema"),
    path("api/docs/", SpectacularSwaggerSplitView.as_view(url_name="api-schema"), name="api-docs"),
]
```

Alasan tiap setting, semuanya **teramati**:

- Tanpa `SWAGGER_UI_DIST`, halaman memuat `https://cdn.jsdelivr.net/npm/swagger-ui-dist@latest/...`:
  tidak dipin dan diblokir CSP `script-src 'self'`. Sidecar menyajikannya dari `/static/`.
- `SpectacularSwaggerView` memakai script inline. Di bawah CSP Django 6 (`script-src 'self'`)
  halaman kosong (0 operasi tampil, galat "Executing inline script violates..."). Dengan
  `SpectacularSwaggerSplitView` script diambil lewat request terpisah dan semua operasi tampil;
  tersisa peringatan gaya inline yang tidak memengaruhi fungsi.
- Bila `DEFAULT_AUTHENTICATION_CLASSES` hanya Token, admin yang login lewat browser mendapat 401
  di `/api/docs/`. `SERVE_AUTHENTICATION` menambahkan sesi khusus untuk view skema dan dokumentasi.
  Pengguna non-admin mendapat 403.

## 2. Envelope di skema

Skema dibangkitkan dari serializer, bukan dari `success_response()`. Tanpa bantuan, operasi detail
mengklaim respons berupa objek polos; **teramati**: respons envelope nyata gagal divalidasi
terhadap skema itu (`'name' is a required property`). List sudah benar bila pagination punya
`get_paginated_response_schema` (lihat `stack-drf`).

```python
# apps/core/api/schema.py
"""Komponen OpenAPI untuk envelope standar (lihat stack-drf)."""
from drf_spectacular.utils import OpenApiResponse
from rest_framework import serializers


class MetaSerializer(serializers.Serializer):
    request_id = serializers.CharField()
    timestamp = serializers.DateTimeField()
    api_version = serializers.CharField()


class ErrorBodySerializer(serializers.Serializer):
    code = serializers.CharField(help_text="Kode stabil untuk logika klien, mis. validation_error, not_found.")
    details = serializers.DictField(required=False, help_text="Per field untuk validation_error.")


class ErrorEnvelopeSerializer(serializers.Serializer):
    success = serializers.BooleanField(help_text="Selalu false.")
    message = serializers.CharField()
    data = serializers.JSONField(allow_null=True, help_text="Selalu null.")
    errors = ErrorBodySerializer()
    meta = MetaSerializer()


_ENVELOPES: dict[str, type] = {}


def envelope(serializer_class, many: bool = False):
    """Bungkus serializer dalam envelope sukses. Satu komponen per serializer (nama stabil)."""
    base = serializer_class.__name__.removesuffix("Serializer")
    name = f"{base}{'List' if many else ''}EnvelopeSerializer"
    if name not in _ENVELOPES:
        _ENVELOPES[name] = type(name, (serializers.Serializer,), {
            "success": serializers.BooleanField(help_text="Selalu true."),
            "message": serializers.CharField(),
            "data": serializer_class(many=many),
            "errors": serializers.JSONField(allow_null=True, help_text="Selalu null."),
            "meta": MetaSerializer(),
            "__module__": __name__,
        })
    return _ENVELOPES[name]


ERROR_DESCRIPTIONS = {
    401: "Token tidak ada atau tidak valid (errors.code: not_authenticated, authentication_failed).",
    403: "Tidak berhak (errors.code: permission_denied).",
    404: "Tidak ada atau milik organisasi lain (errors.code: not_found).",
    409: "Konflik, mis. duplikat.",
    422: "Validasi gagal (errors.code: validation_error, errors.details per field).",
    429: "Terlalu banyak request (errors.code: throttled); lihat header Retry-After.",
}


def error_responses(*codes: int) -> dict:
    return {c: OpenApiResponse(ErrorEnvelopeSerializer, description=ERROR_DESCRIPTIONS[c]) for c in codes}
```

Pemakaian:

```python
from drf_spectacular.utils import extend_schema, extend_schema_view
from apps.core.api.schema import envelope, error_responses


class DatasetDetailView(APIView):
    @extend_schema(summary="Ambil dataset", operation_id="dataset_retrieve", tags=["dataset"],
                   responses={200: envelope(DatasetSerializer), **error_responses(401, 403, 404)})
    def get(self, request, pk: int):
        return success_response(request, DatasetSerializer(get_object_or_404(Dataset, pk=pk)).data)


@extend_schema_view(
    list=extend_schema(summary="Daftar dataset", tags=["dataset"],
                       responses={200: DatasetSerializer(many=True), **error_responses(401, 403)}),  # pagination membungkus
    create=extend_schema(summary="Buat dataset", tags=["dataset"],
                         responses={201: envelope(DatasetSerializer), **error_responses(401, 403, 422)}),
)
class DatasetViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, viewsets.GenericViewSet):
    ...
```

- Komponen yang dihasilkan: `DatasetEnvelope`, `ErrorEnvelope`. `--validate --fail-on-warn` lolos.
- drf-spectacular tidak menambahkan 401/403/404/422 sendiri; tulis lewat `error_responses()`.
- `operation_id` eksplisit menjaga nama method klien hasil generate tetap sama saat URL berubah.
- `get_queryset` yang memakai `request.org` atau atribut request lain menangani
  `swagger_fake_view` (contoh di `stack-drf`).

## 3. Validasi dan perubahan

```bash
python manage.py spectacular --file openapi.yaml --validate --fail-on-warn
git diff --exit-code openapi.yaml   # di CI: gagal bila kontrak berubah tanpa ikut dikomit
```

## 4. Test kontrak (pytest-django)

Memvalidasi respons nyata terhadap skema yang terdokumentasi. **Teramati**: lulus untuk
201/422/200 list/200 detail/404/401 ber-envelope, dan gagal ketika operasi detail kembali
didokumentasikan sebagai serializer polos.

```python
# tests/contract.py
"""Cocokkan respons nyata dengan skema OpenAPI yang dibangkitkan drf-spectacular."""
from functools import lru_cache

from drf_spectacular.generators import SchemaGenerator
from openapi_schema_validator import OAS30Validator, OAS31Validator, validate


@lru_cache(maxsize=1)
def api_schema() -> dict:
    return SchemaGenerator().get_schema(request=None, public=True)


def assert_matches_schema(response, path: str, method: str) -> None:
    """path = path template di skema, mis. "/api/v1/datasets/{id}/"."""
    spec = api_schema()
    operation = spec["paths"][path][method.lower()]
    documented = operation["responses"].get(str(response.status_code))
    assert documented, f"{method.upper()} {path} mengembalikan {response.status_code} yang tidak didokumentasikan"
    if response.status_code == 204 or "content" not in documented:
        return
    schema = documented["content"]["application/json"]["schema"]
    cls = OAS31Validator if spec["openapi"].startswith("3.1") else OAS30Validator
    validate(response.json(), {"components": spec.get("components", {}), **schema}, cls=cls)
```

```python
# tests/test_contract.py
import pytest
from .contract import assert_matches_schema

pytestmark = pytest.mark.django_db
LIST, DETAIL = "/api/v1/datasets/", "/api/v1/datasets/{id}/"


def test_create_and_validation(auth_client):
    assert_matches_schema(auth_client.post(LIST, {"name": "A"}, format="json"), LIST, "post")   # 201
    assert_matches_schema(auth_client.post(LIST, {"name": ""}, format="json"), LIST, "post")    # 422


def test_detail_found_missing_and_anonymous(auth_client, api_client, dataset):
    assert_matches_schema(auth_client.get(f"/api/v1/datasets/{dataset.pk}/"), DETAIL, "get")    # 200
    assert_matches_schema(auth_client.get("/api/v1/datasets/999999/"), DETAIL, "get")           # 404
    assert_matches_schema(api_client.get(f"/api/v1/datasets/{dataset.pk}/"), DETAIL, "get")     # 401
```

Skema JSON default mengizinkan properti tambahan, jadi test ini memastikan field yang
didokumentasikan ada dengan tipe benar, bukan bahwa tidak ada field lain. Untuk kontrak ketat,
tambahkan `additionalProperties: false` di komponen yang memang tertutup.
