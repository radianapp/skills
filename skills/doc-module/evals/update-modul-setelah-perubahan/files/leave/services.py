from django.core.exceptions import PermissionDenied

from .models import LeaveRequest


def submit_leave(user, start, end) -> LeaveRequest:
    """Simpan pengajuan cuti berstatus pending."""
    if end < start:
        raise ValueError("Tanggal selesai sebelum tanggal mulai")
    overlap = LeaveRequest.objects.filter(
        employee=user, start__lte=end, end__gte=start,
    ).exclude(status=LeaveRequest.Status.REJECTED)
    if overlap.exists():
        raise ValueError("Cuti tumpang tindih dengan pengajuan lain")
    return LeaveRequest.objects.create(employee=user, start=start, end=end)


def decide_leave(leave: LeaveRequest, approver, approve: bool) -> LeaveRequest:
    """Setujui atau tolak pengajuan pending; butuh izin leave.approve_leaverequest."""
    if not approver.has_perm("leave.approve_leaverequest"):
        raise PermissionDenied
    if leave.status != LeaveRequest.Status.PENDING:
        raise ValueError("Pengajuan sudah diputuskan")
    leave.status = LeaveRequest.Status.APPROVED if approve else LeaveRequest.Status.REJECTED
    leave.approver = approver
    leave.save(update_fields=["status", "approver"])
    return leave
