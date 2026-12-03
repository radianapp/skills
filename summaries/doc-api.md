---
name: doc-api
source_hash: d569e498d6cd
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini membantu tim menulis "buku petunjuk" resmi untuk layanan data aplikasi mereka (disebut API). Buku petunjuk itu harus cocok dengan cara layanan bekerja sungguh-sungguh. Skill ini juga membuktikan kecocokan itu lewat pemeriksaan otomatis.

## Untuk apa
Aplikasi sering saling bertukar data lewat "pintu layanan" yang disebut API. Pihak lain yang ingin memakai pintu itu butuh petunjuk. Isinya: pintu mana yang ada, apa yang harus dikirim, dan apa jawaban yang akan diterima.

Skill ini memastikan petunjuk tersebut:
- lengkap, mencakup alamat, data yang diminta, jawaban sukses, dan jawaban gagal;
- jujur, artinya sama dengan yang benar-benar dikirim aplikasi;
- terbukti benar lewat pemeriksaan otomatis;
- aman, karena halaman petunjuk tidak dibuka untuk umum.

## Dipakai di mana
- Saat tim membuat atau mengubah pintu layanan baru.
- Saat ada yang meminta dokumentasi API, Swagger, atau OpenAPI. Itu nama format dan halaman petunjuk yang umum dipakai.
- Sebelum layanan dipakai pihak lain, misalnya mitra atau tim lain.

Skill ini hanya untuk layanan yang bertukar data dalam format JSON. Halaman web biasa tidak termasuk.

## Siapa yang memakai
Terutama programmer (developer) dan perancang sistem (architect). Staf dan manajer ikut merasakan manfaatnya. Pihak yang menyambungkan sistemnya ke layanan tim Anda jadi lebih cepat dan lebih sedikit salah paham.

## Contoh kasus
Sebuah tim punya layanan "dataset" yang akan dipakai mitra eksternal. Petunjuk lama rapi, tetapi jawabannya digambarkan polos. Padahal layanan sebenarnya membungkus setiap jawaban dalam format standar proyek.

Skill ini mengajak tim melakukan beberapa hal:
1. Membaca jawaban asli layanan terlebih dahulu.
2. Menulis ulang petunjuk agar sama dengan jawaban asli, termasuk semua kemungkinan gagal, seperti "tidak berhak" atau "data tidak ditemukan".
3. Menjalankan pemeriksaan otomatis yang mencocokkan jawaban asli dengan petunjuk.
4. Memasang halaman petunjuk yang hanya bisa dibuka oleh admin yang sudah masuk.

Hasilnya, mitra menerima petunjuk yang bisa dipercaya. Bila suatu hari petunjuk dan layanan tidak sama, pemeriksaan otomatis langsung memberi tahu.

## Mengapa perlu
Petunjuk yang rapi tetapi salah lebih berbahaya daripada tidak ada petunjuk sama sekali. Pihak lain akan mempercayainya dan membangun sistem di atasnya. Skill ini menuntut dua hal sekaligus: petunjuk yang lengkap dan bukti bahwa petunjuk itu benar. Perubahan yang bisa merusak sistem pemakai juga ketahuan lebih awal, sebelum terlanjur terjadi.

## Bekerja bersama skill lain
- **doc-module**: dipakai sesudahnya untuk mendokumentasikan alur kerja di dalam modul (bagian internal).
- **qa-quality-gate**: dipakai sesudahnya untuk pemeriksaan mutu sebelum rilis.
- **stack-drf**: skill ini mengikuti format jawaban standar dari skill tersebut untuk proyek Django.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Rancangan pintu layanan, atau kode layanan yang sudah ada.
- Aturan proyek soal format jawaban dan pesan kesalahan.

**Yang didapat**
- Petunjuk layanan resmi (spesifikasi OpenAPI).
- Pemeriksaan otomatis yang mencocokkan petunjuk dengan jawaban asli.
- Halaman petunjuk yang terlindungi.
- Catatan serah terima: jumlah pintu layanan, hasil pemeriksaan, dan ketidaksesuaian yang ditemukan beserta usul perbaikannya.

## Tips dan batasan
- Bila format kesalahan bawaan berbeda dari aturan proyek, skill ini mencatatnya apa adanya dan mengusulkan perbaikan. Ia tidak mengubah cara kerja layanan tanpa izin.
- Isi contoh dalam petunjuk tidak boleh memuat kata sandi, token, atau data pribadi asli.
- **Tidak cocok** untuk halaman web biasa, atau untuk jenis layanan selain JSON (misalnya gRPC dan GraphQL).
- **Tidak cocok** untuk menjelaskan alur kerja di dalam sebuah modul. Pakai skill dokumentasi modul untuk itu.
- Panduan rinci hanya tersedia untuk dua kerangka kerja, yaitu Django (DRF) dan FastAPI. Untuk yang lain, hanya prinsip umumnya yang berlaku.
