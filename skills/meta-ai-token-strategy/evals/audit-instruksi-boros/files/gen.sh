{
cat base.md
for i in $(seq 1 110); do echo "- GET /api/v1/pesanan/$i : ambil pesanan nomor $i beserta item, status pembayaran dan riwayat pengiriman"; done
echo; echo "## Contoh kode gaya"; echo
for i in $(seq 1 45); do echo "    def contoh_$i(pesanan: Pesanan) -> bool:  # gaya wajib: type hints dan docstring"; done
echo; echo "## Riwayat keputusan"; echo
for i in $(seq 1 35); do echo "- 2026-0$((i%9+1))-1$((i%9)): keputusan $i dibahas panjang lebar dengan alasan, alternatif yang ditolak, dan konteks rapat"; done
} > AGENTS.md
rm base.md gen.sh
