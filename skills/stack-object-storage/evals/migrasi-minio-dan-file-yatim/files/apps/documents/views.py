from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect

from .models import Document
from .services import get_presigned_download_url


@login_required
def document_download(request, pk):
    document = get_object_or_404(Document, pk=pk, organization=request.user.organization)
    return redirect(get_presigned_download_url(document.file, expires_in=3600))


@login_required
def document_delete(request, pk):
    document = get_object_or_404(Document, pk=pk, organization=request.user.organization)
    document.delete()
    return redirect("documents:list")
