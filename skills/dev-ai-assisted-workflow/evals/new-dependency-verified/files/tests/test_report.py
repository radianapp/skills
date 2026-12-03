from datetime import date

from leave.report import LeaveRow, ringkas


def test_ringkas():
    rows = [LeaveRow("Ani", date(2026, 12, 1), date(2026, 12, 2), "tahunan")]
    assert ringkas(rows)[0]["mulai"] == "2026-12-01"
