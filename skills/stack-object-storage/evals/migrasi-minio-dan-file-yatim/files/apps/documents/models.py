import uuid

from django.db import models


def document_upload_path(instance, filename):
    ext = filename.split(".")[-1]
    return f"documents/{instance.organization_id}/{uuid.uuid4().hex}.{ext}"


class Document(models.Model):
    organization = models.ForeignKey("core.Organization", on_delete=models.CASCADE)
    file = models.FileField(upload_to=document_upload_path)
    original_filename = models.CharField(max_length=255)
    content_type = models.CharField(max_length=100)
    size_bytes = models.PositiveIntegerField()
