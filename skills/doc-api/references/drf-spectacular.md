# DRF + drf-spectacular

## Setup
```python
# settings.py
INSTALLED_APPS += ["drf_spectacular"]
REST_FRAMEWORK = {"DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema"}
SPECTACULAR_SETTINGS = {"TITLE": "<Nama API>", "VERSION": "1.0.0", "SERVE_INCLUDE_SCHEMA": False}

# urls.py
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
urlpatterns += [
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
]
```

## Anotasi endpoint
```python
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample

class RefundView(APIView):
    @extend_schema(
        summary="Ajukan refund pesanan",
        description="Refund hanya untuk pesanan yang diterima maksimal 14 hari lalu.",
        request=RefundRequestSerializer,
        responses={
            201: RefundSerializer,
            422: OpenApiResponse(ErrorSerializer, description="Tidak memenuhi syarat refund"),
            404: OpenApiResponse(ErrorSerializer, description="Pesanan tidak ditemukan"),
        },
        tags=["refund"],
    )
    def post(self, request, order_id: int):
        """Ajukan refund; aturan kelayakan di refund_eligibility()."""
```

## Validasi
```bash
python manage.py spectacular --file openapi.yaml --validate --fail-on-warn
```
