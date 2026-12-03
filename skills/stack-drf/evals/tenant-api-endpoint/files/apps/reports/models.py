import uuid

from django.db import models


class Report(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    org = models.ForeignKey("orgs.Organization", on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    internal_notes = models.TextField(blank=True)  # tidak boleh terbuka ke API
    created_at = models.DateTimeField(auto_now_add=True)
