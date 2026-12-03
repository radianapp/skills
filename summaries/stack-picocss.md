---
name: stack-picocss
source_hash: 3d956c29bb64
generated: 2026-12-02
model: "default CLI"
---

## Singkatnya
Skill ini membantu tim membuat tampilan halaman web yang rapi dengan PicoCSS. PicoCSS adalah kumpulan gaya tampilan siap pakai yang membuat halaman terlihat bagus tanpa banyak pengaturan.

## Untuk apa
Skill ini memastikan halaman web proyek Django memakai PicoCSS dengan benar. Skill ini memberi panduan dan daftar jebakan yang sudah terbukti muncul saat dicoba di browser.

Skill ini juga menjelaskan bahwa PicoCSS sudah tidak dikembangkan lagi. Versi 2.1.1 adalah versi terakhirnya. Karena itu skill ini menyediakan rencana bila suatu hari PicoCSS perlu diganti.

## Dipakai di mana
- Saat menulis atau memeriksa halaman web yang tampilannya memakai PicoCSS.
- Saat menyiapkan warna merek dan mode terang/gelap.
- Saat membuat formulir, tabel, jendela pop-up, dan menu navigasi.
- Saat tim harus memutuskan apakah PicoCSS tetap dipakai atau diganti.

## Siapa yang memakai
- Pengembang web, yang menulis dan memeriksa halaman.
- Desainer, yang menjaga warna dan tampilan sesuai merek.
- Manajer proyek bisa memakai bagian status dan rencana keluar untuk mengambil keputusan.

## Contoh kasus
Dina adalah pengembang di sebuah kantor. Ia membuat formulir pendaftaran, tetapi warna tombol tidak berubah sesuai warna perusahaan. Pesan kesalahan juga tidak tampil merah.

Dina meminta bantuan dengan skill ini. Skill ini menunjukkan dua penyebabnya. Pertama, pengaturan warna ditulis di tempat yang salah. Kedua, pesan kesalahan diletakkan di kotak yang salah, bukan tepat di bawah kolom isian.

Dina memperbaikinya, lalu mencoba tampilan terang, gelap, dan otomatis. Hasilnya, formulir memakai warna perusahaan dan pesan kesalahan tampil jelas.

## Mengapa perlu
- PicoCSS punya aturan tersembunyi. Tanpa panduan, orang sering salah dan sulit menemukan sebabnya.
- Aturan keamanan yang ketat bisa membuat ikon hilang atau tombol tidak bereaksi. Skill ini menunjukkan cara mencegahnya.
- Karena PicoCSS tidak dikembangkan lagi, tim perlu tahu risikonya dan jalan keluarnya sejak awal.
- Keputusan mengganti PicoCSS dicatat secara resmi, bukan diputuskan sendiri-sendiri per fitur.

## Bekerja bersama skill lain
- **stack-htmx**: langkah berikutnya. Skill ini membuat halaman bisa diperbarui sebagian tanpa memuat ulang, misalnya tombol dengan tanda "sedang memproses".
- **stack-blades**: jalur pengganti yang sudah dievaluasi bila PicoCSS perlu ditinggalkan. Skill ini disebut sebagai tiruan PicoCSS yang pengaturan warnanya sama.
- **stack-dasa-ui**: berdiri sendiri dan tidak memakai PicoCSS. Jangan dicampur dengan skill ini.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Kode halaman (template HTML) yang mau dirapikan atau diperiksa.
- Warna merek proyek, bila ingin tampilan disesuaikan.
- Aturan proyek (misalnya AGENTS.md atau catatan keputusan). Aturan proyek menang bila berbeda dari skill ini.

**Yang didapat**
- Kode halaman yang tertata dan memakai PicoCSS dengan benar.
- Pengaturan tampilan yang aman dan tampil benar di mode terang, gelap, dan otomatis.
- Daftar periksa untuk memastikan semuanya sudah benar sebelum dinyatakan selesai.

## Tips dan batasan
- Pakai hanya versi 2.1.1. Jangan memakai "versi terbaru", karena tidak ada versi yang lebih baru.
- Ada daftar periksa di akhir skill ini. Jalankan sebelum menyatakan pekerjaan selesai. Contohnya: setiap kolom isian punya label, dan mode gelap sudah dicoba.
- Skill ini tidak cocok bila proyek memakai Dasa UI atau sistem desain lain.
- PicoCSS tidak punya komponen rumit. Untuk kebutuhan seperti itu, harus ditambah lapisan tampilan khusus proyek.
