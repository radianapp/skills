---
name: stack-dasa-ui
source_hash: b5f9fe8d1686
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini adalah buku panduan untuk membuat tampilan aplikasi web dengan gaya Dasa UI. Isinya aturan agar halaman rapi, seragam, mudah dipakai, dan ramah untuk semua orang.

## Untuk apa
Dasa UI adalah kumpulan "bahan bangunan" tampilan: tombol, formulir, tabel, kotak pesan, dan menu samping. Skill ini memastikan semuanya dipakai dengan benar.

Skill ini membantu agar:
- Formulir tidak terlalu lebar dan tidak tampil polos.
- Warna dan huruf seragam di semua halaman.
- Tema terang dan gelap sama-sama nyaman dibaca.
- Pemakai dengan kebutuhan khusus tetap bisa memakai aplikasi (misalnya pembaca layar dan kontras warna).
- Tampilan pas di ponsel, tablet, komputer, sampai layar TV.

## Dipakai di mana
Skill ini dipakai saat membuat atau memeriksa tampilan aplikasi web yang memakai Dasa UI. Contohnya halaman masuk (login), dasbor, formulir, tabel data, dan jendela kecil (dialog). Skill ini juga berlaku untuk tampilan yang disusun oleh asisten AI.

Skill ini tidak cocok untuk proyek yang memakai gaya tampilan lain.

## Siapa yang memakai
Pemakai utamanya adalah pengembang (orang yang menulis aplikasi) dan perancang tampilan. Staf dan manajer tidak memakainya langsung. Mereka merasakan hasilnya: aplikasi yang konsisten dan mudah dipakai.

## Contoh kasus
Sebuah tim ingin membuat halaman login dan dasbor untuk aplikasi internal. Pengembang meminta asisten AI membuatnya dengan Dasa UI.

Dengan skill ini, asisten:
- Menaruh setiap kolom isian di dalam pembungkus yang benar, sehingga formulir tidak melebar sepanjang layar.
- Memakai kotak pesan di dalam aplikasi, bukan jendela peringatan bawaan peramban (browser).
- Memakai satu tombol oranye utama per layar.
- Menampilkan pesan salah dengan warna merah dan teks jelas yang tetap terlihat sampai diperbaiki.

Hasilnya halaman yang rapi dan seragam. Pengembang juga mendapat laporan terus terang bahwa tampilannya belum dicek langsung di peramban.

## Mengapa perlu
Tanpa panduan, tiap halaman bisa tampil berbeda-beda. Ada formulir yang terlalu lebar, tombol yang membingungkan, atau warna yang sulit dibaca.

Skill ini juga memuat daftar "jebakan" yang sudah terbukti di sumbernya. Contohnya, kelas tombol merah tertentu ternyata tidak ada, jadi hasilnya tidak berwarna. Dengan daftar ini kesalahan umum bisa dihindari sejak awal. Pekerjaan jadi lebih cepat dan hasilnya lebih konsisten.

## Bekerja bersama skill lain
- **design-wireframe-spec:** menyusun rancangan layar lebih dulu. Skill ini lalu mewujudkannya dalam tampilan Dasa UI.
- **stack-django-cotton:** disebut sebagai cara menyusun komponen tampilan di aplikasi Django. Skill ini menjelaskan cara memadukannya dengan Dasa UI.
- **stack-htmx:** disebut untuk bagian halaman yang diperbarui tanpa muat ulang. Skill ini mengatur cara memakainya bersama Dasa UI.
- **doc-html-render:** dapat memakai tema visual Dasa UI v2 untuk dokumen HTML.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Berkas tampilan proyek (templat halaman).
- Kebutuhan layar atau komponen yang ingin dibuat.
- Folder Dasa UI versi 2 dari sumbernya (`github.com/DasaApp/ui`).

**Yang didapat**
- Kode tampilan yang mengikuti kelas, warna, dan aturan Dasa UI v2.
- Daftar periksa sebelum selesai, termasuk catatan jujur bila tampilan belum dicoba di peramban.

## Tips dan batasan
- Skill ini hanya untuk Dasa UI versi 2. Versi 1 hanya untuk proyek lama.
- Isinya diperiksa dari kode sumber, belum dari tampilan asli di peramban. Periksa hasilnya di layar kecil, layar besar, dan tema gelap.
- Bila aturan proyek Anda berbeda, aturan proyek yang dipakai.
- Jangan dipakai untuk proyek dengan gaya tampilan lain. Jangan pula dipakai untuk menggambar rancangan awal layar; gunakan skill rancangan layar untuk itu.
