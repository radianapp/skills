# Django REST Framework: Format Response Standar (Envelope)

## 6. Format Response Standar (Envelope)

Semua endpoint API wajib pakai envelope ini secara konsisten. HTTP status tetap menjalankan fungsinya (jangan selalu 200).

### Struktur Umum

```json
{
  "success": true,
  "message": "Human-readable message.",
  "data": {},
  "errors": null,
  "meta": {
    "request_id": "uuid",
    "timestamp": "ISO-8601",
    "api_version": "v1"
  }
}
```

### Contoh per Kasus

**GET — single resource (200)**
```json
{
  "success": true,
  "message": "Success",
  "data": {"id": 1, "name": "Acme Corp"},
  "errors": null,
  "meta": {"request_id": "8c91e6...", "timestamp": "2026-07-04T12:30:00Z", "api_version": "v1"}
}
```

**POST — created (201)**
```json
{
  "success": true,
  "message": "Token berhasil dibuat.",
  "data": {"key": "abc123..."},
  "errors": null,
  "meta": {"request_id": "..."}
}
```

**DELETE — no content (204)** — body kosong, tidak perlu envelope.

**List (200)**
```json
{
  "success": true,
  "message": "Success",
  "data": [{"id": 1}, {"id": 2}],
  "errors": null,
  "meta": {
    "request_id": "...",
    "api_version": "v1",
    "pagination": {
      "page": 1, "page_size": 20,
      "total_pages": 15, "total_items": 300,
      "has_next": true, "has_previous": false
    }
  }
}
```

**List kosong** — tetap `success: true`, `data: []`, bukan 404.

**Validation Error (422)**
```json
{
  "success": false,
  "message": "Validation failed.",
  "data": null,
  "errors": {
    "code": "validation_error",
    "details": {
      "email": ["Email sudah terdaftar."],
      "password": ["Minimal 8 karakter."]
    }
  },
  "meta": {"request_id": "..."}
}
```

**Permission Denied (403)**
```json
{
  "success": false,
  "message": "Aksi tidak diizinkan untuk role Anda.",
  "data": null,
  "errors": {"code": "permission_denied"},
  "meta": {}
}
```

**Not Found (404)**
```json
{
  "success": false,
  "message": "Resource tidak ditemukan.",
  "data": null,
  "errors": {"code": "not_found"},
  "meta": {}
}
```

**Internal Server Error (500)** — jangan kirim stack trace ke klien; gunakan `request_id` untuk tracing di log.
```json
{
  "success": false,
  "message": "Internal server error.",
  "data": null,
  "errors": {"code": "internal_server_error"},
  "meta": {"request_id": "..."}
}
```

### HTTP Status yang Dipakai

| Status | Kapan |
|---|---|
| 200 | GET/PUT/PATCH sukses |
| 201 | POST create sukses |
| 202 | Accepted — proses async (Celery task) |
| 204 | DELETE sukses, tidak ada body |
| 400 | Bad request (malformed input) |
| 401 | Unauthorized (token tidak ada/invalid) |
| 403 | Forbidden (auth OK, tapi tidak punya izin) |
| 404 | Not found |
| 409 | Conflict (mis. duplikat) |
| 422 | Validation error (input valid secara sintaks, gagal validasi bisnis) |
| 429 | Rate limit |
| 500 | Internal server error |
| 503 | Service unavailable |

**Hindari**: selalu return 200 lalu sisipkan error di body — ini melanggar semantik HTTP dan menyulitkan integrasi.

### Implementasi Helper

Buat di `apps/core/api/responses.py`:

```python
# apps/core/api/responses.py
import uuid
from django.utils import timezone
from rest_framework.response import Response
from rest_framework import status as http_status


def _meta(extra: dict = None) -> dict:
    """Base meta — request_id + timestamp + api_version."""
    m = {
        "request_id": str(uuid.uuid4()),
        "timestamp": timezone.now().isoformat(),
        "api_version": "v1",
    }
    if extra:
        m.update(extra)
    return m


def success_response(data=None, message: str = "Success", status_code: int = http_status.HTTP_200_OK, meta: dict = None):
    """
    TUJUAN: Buat response sukses dengan envelope standar.

    DIPANGGIL DARI: APIView di seluruh apps/
    """
    return Response(
        {
            "success": True,
            "message": message,
            "data": data,
            "errors": None,
            "meta": _meta(meta),
        },
        status=status_code,
    )


def error_response(code: str, message: str, status_code: int = http_status.HTTP_400_BAD_REQUEST, details: dict = None):
    """
    TUJUAN: Buat response error dengan envelope standar.

    DIPANGGIL DARI: APIView, custom exception handler
    """
    errors = {"code": code}
    if details:
        errors["details"] = details
    return Response(
        {
            "success": False,
            "message": message,
            "data": None,
            "errors": errors,
            "meta": _meta(),
        },
        status=status_code,
    )


def list_response(data: list, message: str = "Success", pagination: dict = None, meta: dict = None):
    """
    TUJUAN: Buat response list dengan envelope + pagination di meta.

    DIPANGGIL DARI: APIView list endpoint
    """
    extra = meta or {}
    if pagination:
        extra["pagination"] = pagination
    return Response(
        {
            "success": True,
            "message": message,
            "data": data,
            "errors": None,
            "meta": _meta(extra),
        },
        status=http_status.HTTP_200_OK,
    )
```

Pakai di view:
```python
from apps.core.api.responses import success_response, error_response, list_response

class TokenCreateView(APIView):
    def post(self, request):
        token = token_service.get_or_create_token(user=request.user)
        return success_response(
            data=TokenSerializer(token).data,
            message="Token berhasil dibuat.",
            status_code=201,
        )
```

> **Catatan**: Custom exception handler DRF (agar error otomatis pakai envelope ini) bisa ditambahkan kemudian; sebelum itu, panggil helper manual di setiap view.

---

