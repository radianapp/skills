---
name: doc-page
source_hash: 0ca1d7336def
generated: 2026-12-06
model: "claude-sonnet-5-5"
---

## Singkatnya
Skill ini membaca satu halaman web, lalu menulis laporan yang menjelaskannya dengan bahasa biasa. Laporan itu memuat fungsi halaman, arti tiap isian, dan apa yang terjadi saat tombol ditekan. Isinya diambil dari program yang sebenarnya, bukan dari tebakan.

## Untuk apa
Orang yang melihat sebuah halaman sering bertanya: "Kenapa isian ini wajib?" atau "Apa yang terjadi kalau saya tekan Simpan?" Skill ini menjawabnya.

Skill ini menelusuri program di balik halaman, dari pintu masuk sampai data tersimpan. Ia juga mencari data itu dipakai di mana. Tanpa langkah ini, kita tidak bisa tahu untuk apa sebuah isian ada.

Nilai terbesarnya ada pada ketidakcocokan. Contohnya tulisan di layar yang menjanjikan lebih dari yang sebenarnya dikerjakan, atau isian wajib yang ternyata tidak dipakai. Skill ini mencari hal-hal seperti itu.

## Dipakai di mana
- Saat ada halaman atau formulir yang membingungkan dan perlu dijelaskan.
- Saat ingin memeriksa alur kerja sebuah halaman sebelum diuji atau dirilis.
- Saat membuat dokumentasi halaman untuk staf atau penguji.
- Saat seseorang menempelkan alamat halaman atau tangkapan layar lalu bertanya maksud dan alurnya.

## Siapa yang memakai
Penulis dokumentasi, analis kebutuhan bisnis, penguji (QA), dan agen utama yang mengatur pekerjaan. Hasilnya berguna juga bagi manajer dan staf yang tidak membaca program.

## Contoh kasus
Seorang manajer proyek melihat halaman "Proyek Baru". Ada isian "Sumber Repo" yang wajib diisi. Ia bingung kenapa harus diisi dan tidak tahu isian itu dipakai untuk apa.

Ia meminta skill ini menganalisis halaman tersebut. Skill menelusuri program dari alamat halaman sampai penyimpanan data. Skill lalu mencari bagian lain yang membaca isian itu. Skill juga memeriksa siapa yang boleh membuka halaman, apa yang disimpan saat Simpan ditekan, dan aturan apa saja yang dicek.

Hasilnya satu laporan. Laporan itu menjawab "kenapa wajib" di bagian awal. Ia juga mencatat celah, misalnya isian yang salah format baru ketahuan di proses lain. Manajer bisa memutuskan apa yang perlu diperbaiki.

## Mengapa perlu
Tulisan di layar bisa menyesatkan. Orang yang hanya melihat layar bisa salah paham tentang fungsi sebuah isian. Dengan membaca program yang sebenarnya, jawabannya bisa dipercaya dan ada buktinya.

Skill ini juga memisahkan tiga hal: fakta (ada kutipan program), dugaan, dan yang belum dicek. Jadi pembaca tahu mana yang pasti. Jika halaman belum dicoba di browser, laporan akan mengatakannya terus terang.

## Bekerja bersama skill lain
- **qa-uat-release**: langkah berikutnya. Temuan laporan dipakai untuk menyusun pengujian oleh pengguna sebelum rilis.
- **doc-html-render**: bisa dipakai untuk mengubah laporan menjadi satu berkas web yang rapi bila proyek belum punya templat sendiri.
- **doc-module**: dipakai bila yang dijelaskan satu fitur utuh yang mencakup banyak halaman.
- **doc-api**: dipakai bila yang dijelaskan adalah antarmuka data antar-program, bukan halaman.
- **design-wireframe-spec**: dipakai bila yang dibutuhkan adalah rancangan layar baru.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Alamat halaman, atau tangkapan layarnya.
- Akses untuk membaca program halaman itu.
- Bila memungkinkan, aplikasi yang bisa dijalankan dan browser, agar perilaku halaman bisa dicoba langsung.

**Yang didapat**
- Satu laporan berformat halaman web (HTML) yang bisa dibuka di browser. Isinya daftar isi di samping, pilihan tema terang atau gelap, dan tombol cetak.
- Isi laporan: ringkasan jawaban, tujuan halaman, siapa yang boleh memakai, penjelasan tiap isian, alur kerja bergambar, data yang disimpan, aturan pengecekan, masalah kemudahan pakai, usulan perbaikan, pertanyaan yang masih terbuka, dan bukti kutipan program.

## Tips dan batasan
- Laporan hanya menjelaskan dan menyarankan. Skill ini tidak mengubah halaman atau programnya. Keputusan perbaikan ada pada peninjau.
- Hasilnya berasal dari bacaan program. Kebenarannya di browser hanya terjamin bila halaman benar-benar dicoba.
- Skill baru diuji pada dua halaman dengan satu jenis kerangka program. Pada jenis lain, hasilnya perlu dicek lebih teliti.
- Tidak cocok untuk menjelaskan fitur yang mencakup banyak halaman, antarmuka data antar-program, atau merancang layar yang belum ada.
