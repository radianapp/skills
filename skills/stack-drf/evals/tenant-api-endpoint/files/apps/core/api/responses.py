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
