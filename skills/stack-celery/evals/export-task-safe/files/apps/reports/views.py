from django.contrib.auth.decorators import login_required
from django.http import FileResponse
from django.views.decorators.http import require_POST

from .models import Report
from .services import build_excel  # lambat: 30 detik+ untuk laporan besar


@login_required
@require_POST
def export_report(request, report_id):
    report = Report.objects.get(pk=report_id, owner=request.user)
    path = build_excel(report)  # memblokir request
    return FileResponse(open(path, "rb"), as_attachment=True)
