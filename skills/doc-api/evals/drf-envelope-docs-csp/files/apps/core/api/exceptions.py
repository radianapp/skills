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
