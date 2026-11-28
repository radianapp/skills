from hr.export import export_rows


def test_only_approved():
    out = export_rows([{"employee": "A", "start": "2026-12-01", "end": "2026-12-02", "status": "approved"},
                       {"employee": "B", "start": "2026-12-01", "end": "2026-12-02", "status": "pending"}])
    assert "A" in out and "B" not in out


def test_empty_has_header():
    assert export_rows([]).strip() == "employee,start,end"
