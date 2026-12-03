import logging
import os

from django.conf import settings
from django.db import connection
from django.http import FileResponse, JsonResponse

logger = logging.getLogger(__name__)


def download(request, doc_id):
    logger.info("download doc=%s user=%s token=%s", doc_id, request.user, request.headers.get("Authorization"))
    with connection.cursor() as cur:
        cur.execute(f"SELECT path, owner_id FROM documents WHERE id = {doc_id}")
        row = cur.fetchone()
    if row is None:
        return JsonResponse({"error": "not found"}, status=404)
    return FileResponse(open(os.path.join(settings.MEDIA_ROOT, row[0]), "rb"))


def preview(request):
    name = request.GET.get("file", "")
    try:
        return FileResponse(open(os.path.join(settings.MEDIA_ROOT, name), "rb"))
    except Exception as exc:
        return JsonResponse({"error": str(exc)}, status=500)
