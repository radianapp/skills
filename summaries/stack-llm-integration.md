---
name: stack-llm-integration
source_hash: 02df9924a7fd
generated: 2026-12-12
model: "default CLI"
---

## Singkatnya

Skill ini adalah panduan untuk memasang kecerdasan buatan (AI) ke dalam aplikasi web atau sistem perusahaan agar biayanya terkendali, kecepatannya aman, dan hasilnya tidak merusak data. Skill ini memastikan aplikasi tetap berjalan lancar meskipun server AI lokal sedang penuh atau layanan AI di internet sedang terganggu.

## Untuk apa

Skill ini membantu tim pengembang membangun fitur AI seperti membuat ringkasan otomatis, mengelompokkan data, mengambil informasi penting dari teks, atau tanya jawab. Aturan di dalamnya mencegah biaya membengkak karena penggunaan berulang. Selain itu, panduan ini menjaga agar jawaban AI yang tidak sesuai format tidak langsung masuk ke basis data (tempat penyimpanan data aplikasi) dan menjaga agar data pribadi pelanggan tidak bocor ke pihak luar.

## Dipakai di mana

Skill ini digunakan saat tim sedang membangun atau memeriksa fitur AI di dalam aplikasi web atau sistem belakang layar (backend). Cocok dipakai ketika aplikasi perlu menggabungkan AI yang terpasang di komputer sendiri dengan layanan AI berbayar di internet sebagai cadangan.

## Siapa yang memakai

Skill ini dipakai oleh pengembang aplikasi (developer) dan perancang sistem (architect).

## Contoh kasus

Sebuah perusahaan ingin membuat fitur ringkasan otomatis untuk dokumen pelanggan di aplikasi web mereka. Sebelumnya, biaya tagihan AI melonjak karena satu dokumen yang sama diproses berkali-kali dan aplikasi sering macet saat banyak pengguna mengakses bersamaan. Dengan mengikuti panduan skill ini, tim pengembang memasang batas anggaran harian, memproses ringkasan di latar belakang agar layar pengguna tidak macet, dan memakai server AI lokal untuk dokumen rahasia. Hasilnya, biaya bulanan terkendali, aplikasi tetap responsif, dan data rahasia tetap aman.

## Mengapa perlu

Tanpa aturan yang jelas, fitur AI di aplikasi bisa sangat boros biaya, lambat, atau bahkan membuat seluruh aplikasi lumpuh saat banyak orang memakainya. Jawaban AI juga sering berubah formatnya sehingga bisa merusak data perusahaan jika tidak diperiksa lebih dulu. Skill ini memberikan pagar pengaman agar fitur AI siap dipakai secara nyata oleh banyak pengguna.

## Bekerja bersama skill lain

Berdiri sendiri.

## Bahan masuk dan hasil

**Yang perlu disiapkan:**
- Kebutuhan fitur AI yang ingin dibuat (misalnya ringkasan atau tanya jawab).
- Daftar layanan atau model AI yang tersedia di proyek.
- Batas kecepatan respons, kapasitas perangkat keras, dan anggaran biaya bulanan.

**Yang didapat:**
- Rancangan dan kode penghubung AI yang rapi di satu tempat.
- Aturan pemeriksaan format jawaban AI sebelum data disimpan.
- Catatan pemakaian AI untuk memantau biaya dan kecepatan.
- Daftar periksa keamanan dan uji coba sebelum fitur diluncurkan.

## Tips dan batasan

- Selalu uji perubahan perintah AI pada beberapa contoh data nyata sebelum dipakai oleh pengguna.
- Gunakan cara kerja biasa (tanpa AI) untuk tugas sederhana seperti menghitung angka atau mengecek format teks, agar lebih cepat dan hemat.
- Skill ini **tidak cocok** dipakai jika Anda hanya ingin menjalankan program AI lewat baris perintah komputer (CLI) atau jika Anda hanya ingin menulis artikel.
- Skill ini tidak menentukan harga atau merek layanan AI tertentu; semua pilihan merek dan biaya tetap mengikuti pengaturan proyek Anda sendiri.
