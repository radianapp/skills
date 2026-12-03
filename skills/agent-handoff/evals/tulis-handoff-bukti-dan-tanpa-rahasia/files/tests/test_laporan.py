from app.laporan import laporan_v2

def test_v2():
    assert laporan_v2(None)['ok'] is True
