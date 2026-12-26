---
name: design-stitch
source_hash: 91af2f7bd56b
generated: 2026-12-26
model: "claude-haiku-5-5"
---

## Singkatnya
Skill ini membantu Anda menulis perintah tertulis yang tepat untuk Google Stitch, alat desain buatan Google yang membuat tampilan layar dari teks. Hasilnya adalah tampilan layar yang lebih rapi, tetap memuat fungsi penting, dan konsisten antar layar.

## Untuk apa
Skill ini dipakai saat Anda ingin mendesain ulang halaman aplikasi yang sudah ada, atau membuat layar baru. Anda sering menyebut hal seperti "kekinian", "tidak ribet", atau "mudah digunakan". Kata-kata itu terlalu umum bagi Stitch. Skill ini menerjemahkannya menjadi ukuran dan aturan tampilan yang jelas, misalnya jarak, warna, dan letak tombol.

Skill ini juga membantu Anda memilih mode yang tepat di Stitch. Ada tiga mode: mode untuk merancang dari screenshot dengan revisi terarah, mode cepat untuk mencoba beberapa alternatif, dan mode untuk menguji alur klik antar layar.

## Dipakai di mana
Skill ini dipakai sebelum coding, saat tahap desain tampilan dengan Stitch. Anda menyalin perintah yang disusun skill ke Stitch, lalu memolesnya langkah demi langkah.

## Siapa yang memakai
- **Desainer** yang ingin hasil awal dari Stitch lebih terarah.
- **Pengembang** yang perlu tampilan yang jelas sebelum menulis kode.
- **Manajer produk** yang ingin menjelaskan keinginan tampilan dengan kata-kata yang bisa diukur.

## Contoh kasus
Ibu Sari mengelola aplikasi internal kantor. Halaman login lamanya terlihat padat dan membingungkan. Ia menempelkan screenshot halaman itu dan meminta tampilan yang lebih modern dan mudah dipakai.

Skill memeriksa screenshot dan mencatat semua yang wajib dipertahankan, seperti kolom email, kolom kata sandi, tombol "Masuk", dan tautan "Lupa password?". Skill lalu menyusun satu perintah lengkap dalam Bahasa Inggris, dengan label layar tetap dalam Bahasa Indonesia. Ibu Sari menyalinnya ke Stitch. Hasilnya adalah halaman login yang lebih bersih dan tetap memuat semua fungsi lama. Setelah itu ia mencoba tiga perintah lanjutan, satu per satu, untuk memoles bagian tertentu.

## Mengapa perlu
Stitch sering menghapus tautan atau tombol penting saat diminta menyederhanakan tampilan. Stitch juga mudah mengubah seluruh label menjadi Bahasa Inggris jika bahasanya tidak dikunci. Skill ini mencegah kedua masalah itu. Hasilnya lebih cepat tercapai dan lebih sedikit tenaga terbuang untuk mengulang.

## Bekerja bersama skill lain
- **tool-radian-design**: Setelah desain disetujui, skill ini memeriksa kontras warna dan mengubah panduan gaya (DESIGN.md) menjadi token yang bisa dipakai kode.
- **tool-radian-kit-use**: Bila proyek memakai radian-kit, skill ini membantu menyinkronkan panduan gaya ke proyek.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Screenshot halaman lama, atau deskripsi layar.
- Tujuan utama layar dan siapa penggunanya.
- Daftar elemen yang wajib ada, misalnya tombol dan kolom.
- Panduan gaya proyek (DESIGN.md), bila sudah ada.

**Yang didapat**
- Saran mode yang sebaiknya dipakai di Stitch.
- Satu perintah utama yang siap disalin.
- Dua atau tiga perintah lanjutan untuk revisi kecil.
- Langkah lanjutan untuk menyimpan gaya dan memakainya di layar berikutnya.

## Tips dan batasan
- **Ubah satu hal per perintah.** Jika banyak hal diubah sekaligus, Stitch sering merusak bagian yang sudah baik.
- **Simpan hasil sebelum mencoba perubahan besar.** Buat salinan atau cabang terpisah di Stitch.
- **Jangan dipakai untuk spesifikasi resmi lintas tim.** Untuk dokumen itu, gunakan skill design-wireframe-spec.
- **Jangan dipakai untuk pemeriksaan kontras atau penulisan kode.** Pemeriksaan kontras ada di tool-radian-design, sedangkan kode produksi harus dibuat terpisah.
