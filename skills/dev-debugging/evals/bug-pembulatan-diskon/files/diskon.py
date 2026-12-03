def diskon(harga, persen):
    potongan = harga * persen / 100
    return int(harga - potongan)
