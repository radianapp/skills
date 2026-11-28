from datetime import date


def hitung_hari_cuti(mulai: date, selesai: date) -> int:
    """Hitung jumlah hari cuti antara dua tanggal (inklusif)."""
    if selesai < mulai:
        raise ValueError("Tanggal selesai sebelum tanggal mulai")
    return (selesai - mulai).days + 1
