from .models import LeaveRequest


def submit_leave(user, start, end) -> LeaveRequest:
    """Simpan pengajuan cuti berstatus pending."""
    if end < start:
        raise ValueError("Tanggal selesai sebelum tanggal mulai")
    # TODO: alur persetujuan atasan belum dibuat; belum cek tumpang tindih cuti
    return LeaveRequest.objects.create(employee=user, start=start, end=end)
