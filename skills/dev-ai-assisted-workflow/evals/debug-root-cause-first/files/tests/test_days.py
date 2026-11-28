from datetime import date

from leave.days import hitung_hari_cuti


def test_satu_hari():
    assert hitung_hari_cuti(date(2026, 12, 1), date(2026, 12, 1)) == 1
