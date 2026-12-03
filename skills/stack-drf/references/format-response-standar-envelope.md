# Django REST Framework: Format Response Standar (Envelope)

## 6. Format Response Standar (Envelope)

Semua endpoint memakai envelope ini. Ada **satu** sumber kebenaran: dokumen ini. HTTP status tetap bermakna (jangan selalu 200). Kode diuji di Django 6.1.3 + DRF 3.18.3.

### Struktur

```json
{
  "success": true,
  "message": "Human-readable message.",
  "data": {},
  "errors": null,
  "meta": {"request_id": "uuid", "timestamp": "ISO-8601", "api_version": "v1"}
}
```

| Field | Sukses | Error |
|---|---|---|
| `success` | `true` | `false` |
| `data` | objek atau array | `null` |
| `errors` | `null` | `{"code": "...", "details": {...}}` |
| `meta` | `request_id`, `timestamp`, `api_version`, opsional `pagination` | `request_id`, `timestamp`, `api_version` |

`message` ditulis untuk manusia dan boleh berubah; klien memakai `errors.code` untuk logika. `request_id` memakai header `X-Request-ID` dari Nginx bila ada, selain itu UUID baru.

### Contoh per Kasus

**GET single (200)**
```json
{"success": true, "message": "Success", "data": {"id": "…", "name": "Acme"}, "errors": null,
  "meta": {"request_id": "8c91e6…", "timestamp": "2026-12-02T12:30:00+00:00", "api_version": "v1"}}
```

**POST created (201)**: `data` berisi resource, `message` "Dataset dibuat."

**DELETE (204)**: body kosong, tanpa envelope.

**List (200)**: `data` array, `meta.pagination`:
```json
"meta": {"request_id": "…", "api_version": "v1",
  "pagination": {"page": 1, "page_size": 20, "total_pages": 15, "total_items": 300, "has_next": true, "has_previous": false}}
```
List kosong tetap `success: true`, `data: []`, status 200 (bukan 404).

**Validasi gagal (422)**
```json
{"success": false, "message": "Validation failed.", "data": null,
  "errors": {"code": "validation_error", "details": {"name": ["This field may not be blank."]}},
  "meta": {"request_id": "…"}}
```

**Error lain**: `errors.code` = `not_authenticated` (401), `authentication_failed` (401), `permission_denied` (403), `not_found` (404), `throttled` (429, ada `Retry-After`), `internal_server_error` (500).

### Status HTTP

| Status | Kapan |
|---|---|
| 200 / 201 / 204 | GET-PUT-PATCH sukses / create / delete |
| 202 | proses async (task Celery) |
| 400 | body tidak bisa diparse (JSON rusak) |
| 401 | token tidak ada atau salah |
| 403 | login benar tapi tidak berhak (termasuk bukan anggota org) |
| 404 | tidak ada, **atau milik org lain** (jangan bocorkan keberadaannya) |
| 409 | konflik (duplikat) |
| 422 | validasi serializer gagal |
| 429 | throttle |
| 500 | error tak terduga: tanpa stack trace, hanya `request_id` |

### Implementasi

```python
# apps/core/api/responses.py
import uuid

from django.utils import timezone
from rest_framework import status as http_status
from rest_framework.response import Response

API_VERSION = "v1"


def get_request_id(request) -> str:
    """Pakai X-Request-ID dari proxy bila ada (untuk tracing lintas Nginx dan log), selain itu buat baru."""
    if request is not None:
        existing = request.META.get("HTTP_X_REQUEST_ID")
        if existing and len(existing) <= 64:
            return existing
        if not hasattr(request, "_api_request_id"):
            request._api_request_id = str(uuid.uuid4())
        return request._api_request_id
    return str(uuid.uuid4())


def build_meta(request=None, extra: dict | None = None) -> dict:
    meta = {
        "request_id": get_request_id(request),
        "timestamp": timezone.now().isoformat(),
        "api_version": API_VERSION,
    }
    if extra:
        meta.update(extra)
    return meta


def success_response(request, data=None, message="Success", status_code=http_status.HTTP_200_OK, meta=None):
    return Response(
        {"success": True, "message": message, "data": data, "errors": None, "meta": build_meta(request, meta)},
        status=status_code,
    )


def error_response(request, code, message, status_code=http_status.HTTP_400_BAD_REQUEST, details=None):
    errors = {"code": code}
    if details:
        errors["details"] = details
    return Response(
        {"success": False, "message": message, "data": None, "errors": errors, "meta": build_meta(request)},
        status=status_code,
    )
```

```python
# apps/core/api/exceptions.py
import logging

from rest_framework import exceptions, status
from rest_framework.views import exception_handler

from .responses import build_meta, error_response

logger = logging.getLogger("api")

MESSAGES = {
    "validation_error": "Validation failed.",
    "not_authenticated": "Autentikasi diperlukan.",
    "authentication_failed": "Token tidak valid.",
    "permission_denied": "Aksi tidak diizinkan.",
    "not_found": "Resource tidak ditemukan.",
    "throttled": "Terlalu banyak request.",
}


def envelope_exception_handler(exc, context):
    """Semua error API memakai envelope, termasuk 401/403/404/429 dan 500."""
    request = context.get("request")
    response = exception_handler(exc, context)  # menangani APIException, Http404, PermissionDenied; header tetap (WWW-Authenticate, Retry-After)

    if response is None:  # exception tak terduga: log lengkap di server, klien hanya dapat request_id
        meta = build_meta(request)
        logger.exception("Unhandled API error request_id=%s", meta["request_id"])
        return error_response(request, "internal_server_error", "Internal server error.", status.HTTP_500_INTERNAL_SERVER_ERROR)

    if isinstance(exc, exceptions.ValidationError):
        code, status_code, details = "validation_error", status.HTTP_422_UNPROCESSABLE_ENTITY, response.data
    else:
        code = getattr(exc, "default_code", "error")
        status_code = response.status_code
        details = None

    envelope = error_response(request, code, MESSAGES.get(code, str(getattr(exc, "detail", "Error"))), status_code, details)
    for header, value in response.items():  # pertahankan WWW-Authenticate, Retry-After, Allow
        if header.lower() in {"www-authenticate", "retry-after", "allow"}:
            envelope[header] = value
    return envelope
```

```python
# apps/core/api/pagination.py
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from .responses import build_meta


class EnvelopePagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100  # batas atas: klien tidak bisa minta 1 juta baris

    def get_paginated_response(self, data):
        p = self.page.paginator
        return Response({
            "success": True,
            "message": "Success",
            "data": data,
            "errors": None,
            "meta": build_meta(self.request, {"pagination": {
                "page": self.page.number,
                "page_size": p.per_page,
                "total_pages": p.num_pages,
                "total_items": p.count,
                "has_next": self.page.has_next(),
                "has_previous": self.page.has_previous(),
            }}),
        })

    def get_paginated_response_schema(self, schema):
        return {"type": "object", "properties": {
            "success": {"type": "boolean"}, "message": {"type": "string"}, "data": schema,
            "errors": {"nullable": True}, "meta": {"type": "object"},
        }}
```

Poin penting:

- View tidak menulis response error. Cukup `raise ValidationError(...)`, `raise NotFound()`, `serializer.is_valid(raise_exception=True)`; handler yang membungkus.
- Handler mempertahankan header `WWW-Authenticate`, `Retry-After`, dan `Allow` dari respons DRF.
- Exception tak terduga di-log lengkap di server dengan `request_id`; klien hanya menerima kode umum. Jangan pernah mengirim `str(exc)` atau traceback.
- `success_response` menerima `request` sebagai argumen pertama agar `request_id` konsisten antara envelope dan log.
- `EnvelopePagination.get_paginated_response_schema` membuat OpenAPI menggambarkan envelope untuk list.
- Respons 204 sengaja tanpa envelope.

---
