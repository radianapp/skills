from diskon import diskon

def test_diskon_bulat():
    assert diskon(1000, 10) == 900

def test_diskon_pembulatan():
    # 999 - 149.85 = 849.15 -> 849 ; 995 - 149.25 = 845.75 -> 846
    assert diskon(999, 15) == 849
    assert diskon(995, 15) == 846
