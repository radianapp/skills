# Gaya on-brand di FigCraft

Dipakai bila layar harus tampak seperti produk jadi dengan design system proyek, bukan abu-abu.
Prinsip: **design system adalah sumber kebenaran visual**; FigCraft hanya merender turunannya.
Nilai tidak boleh dikarang; ambil dari skill stack atau berkas CSS proyek.

## Urutan kerja

1. **Tetapkan design system.** Baca `AGENTS.md` proyek, lalu skill stack-nya
   (`stack-dasa-ui`, `stack-picocss`, dst). Tidak ada yang cocok: tanya user, jangan menebak.
2. **Kumpulkan token** dari skill dan, bila ada, dari `styles.css` proyek (warna, font,
   radius, jarak, ukuran teks). Token yang tidak ditemukan ditulis "tidak diketahui" dan diberi
   nilai netral yang dilaporkan ke user, bukan diam-diam dibuat sendiri.
3. **Daftarkan token di FigCraft dulu**, baru dipakai. Cek `list_commands` (filter `variable`
   dan `style`) untuk membuat variabel warna dan style teks; bila tidak tersedia, buat satu
   frame "Token" di halaman dan rujuk nilainya dari sana. Hindari hex acak per layer.
4. **Samakan struktur komponen** dengan design system (form dibatasi lebarnya dan tiap input
   punya label dan ruang, tombol utama berbeda dari sekunder, pesan error di dekat field).
5. **Verifikasi dengan screenshot** terhadap contoh nyata (style guide atau halaman proyek) dan
   laporkan selisih yang diketahui.

## Dasa UI v2 (dari `stack-dasa-ui`)

| Unsur | Nilai yang terdokumentasi |
|---|---|
| Teks utama | navy `#00092C` |
| Heading dan nav aktif | `#142B4F` |
| Biru (aksi, tautan) | `#086AD8`, hover `#378CFF` |
| Oranye (CTA) | `#FF5F00`, hover `#D94F00` |
| Teks oranye kecil di latar terang | `#C24100` (tombol oranye berteks putih: teks tebal ≥ 18px) |
| Heading dan tombol | Montserrat |
| Navigasi dan label UI | DM Sans |
| Paragraf panjang | Roboto |
| Ukuran | H1 26-36, H2 20-26, H3 17-20, body 16, label UI 14, caption 12 px |
| Latar, permukaan, border | token adaptif terang/gelap; ambil nilainya dari `styles.css` v2 |

Aturan struktur yang ikut digambar: input selalu di dalam `.field` (label di atas, ruang
cukup), form dibatasi lebarnya (`.form` atau kartu form), bukan selebar layar; layar aplikasi
memakai app shell (sidebar permanen di desktop, drawer di perangkat kecil) dan topbar;
tanpa dialog native, konfirmasi berupa dialog di dalam halaman; tema terang dan gelap
dengan warna brand tetap sama.

Radius sudut, jarak, dan warna latar tidak tercantum di skill; ambil dari `v2/styles.css`
proyek (`--radius-*`, `--stack-gap`, `--color-*`) atau tandai "tidak diketahui".
Font belum terpasang di FigCraft: bila tidak tersedia, pakai pengganti terdekat dan laporkan.

## Setelah selesai

Catat di "Jembatan desain" pada spesifikasi: design system dan versinya, sumber token, dan
selisih yang diketahui. Spesifikasi (bukan gambar) tetap sumber kebenaran perilaku.
