from dataclasses import dataclass
from datetime import date


@dataclass
class LeaveRow:
    nama: str
    mulai: date
    selesai: date
    jenis: str


def ringkas(rows: list[LeaveRow]) -> list[dict]:
    """Ubah daftar cuti menjadi baris laporan (dict) untuk ditampilkan."""
    return [{"nama": r.nama, "mulai": r.mulai.isoformat(), "selesai": r.selesai.isoformat(), "jenis": r.jenis} for r in rows]
