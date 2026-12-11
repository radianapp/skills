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

## Dasa UI v3 (dari `stack-dasa-ui`)

| Unsur | Nilai yang terdokumentasi |
|---|---|
| Font display (`--font-display`) | Plus Jakarta Sans |
| Font isi dan UI (`--font-body`) | Inter |
| Font kode (`--font-mono`) | JetBrains Mono |
| Warna palet | OKLCH dinamis dari seed hue `data-palette` (`dasa`, `mint`, `sky`, `peach`, `lavender`, `sakura`, `aqua`); ambil nilai persis dari `v3/styles.css` proyek |
| Token warna | `--color-primary`, `-primary-hover`, `-primary-container`, `-on-primary`, `-secondary`, `-secondary-text` (teks oranye di latar terang), `-bg`, `-surface`, `-surface-low`, `-surface-high`, `-border`, `-ink`, `-heading`, `-muted`, `-success`, `-warning`, `-danger` |
| Bentuk & bayangan | `--radius-xs\|sm\|md\|lg\|xl\|pill` (pill pada `.btn`, besar pada `.card`), `--shadow-xs\|sm\|md\|float` |
| Spasi & density | `--sp-1`..`--sp-7` dikali `--density-factor` (`data-density`: `comfortable` \| `compact`) |

Aturan struktur yang ikut digambar: input selalu di dalam `.field` dengan `.field__label` (tidak "telanjang"), form dibatasi lebarnya (`.form-narrow` atau kartu form), bukan selebar layar; v3 memakai top bar (`.showcase-bar`) dan grid (`.container`, `.grid-2/3/4`, `.bento-grid`), tanpa sidebar/app shell bawaan; tanpa dialog native, konfirmasi berupa modal (`.modal-backdrop` > `.modal-box`) atau `<dialog>`; mendukung `data-theme="light|dark"` dengan token yang sama.

Nilai numerik persis (warna OKLCH/hex tiap palet, radius piksel, dan jarak `--sp-*`) tidak tercantum di skill; ambil dari `v3/styles.css` proyek atau tandai "tidak diketahui".
Font belum terpasang di FigCraft: bila tidak tersedia, pakai pengganti terdekat dan laporkan.

## Setelah selesai

Catat di "Jembatan desain" pada spesifikasi: design system dan versinya, sumber token, dan
selisih yang diketahui. Spesifikasi (bukan gambar) tetap sumber kebenaran perilaku.
