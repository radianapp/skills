from app.laporan import ekspor

def test_ekspor():
    assert ekspor([[1, 2]]) == '1,2'
