---
name: tool-radian-design
source_hash: ad7dc310628b
generated: 2026-12-26
model: "claude-haiku-5-5"
---

## Singkatnya
Skill ini membantu tim memeriksa dan menyiapkan aturan warna sebuah aplikasi, supaya tulisan mudah dibaca dan tampilannya konsisten. Hasilnya bisa langsung dipakai oleh pembuat kode.

## Untuk apa
Skill ini dipakai untuk tiga hal:
- Memeriksa apakah kombinasi warna mudah dibaca. Alat mengukur selisih terang-gelap antara teks dan latar, lalu menandai pasangan yang terlalu mirip.
- Memperbaiki warna yang gagal secara otomatis. Perubahan ini langsung menimpa berkas aturan desain, jadi harus disetujui dulu.
- Mengubah aturan desain menjadi berkas yang bisa dibaca komputer, misalnya untuk situs web atau aplikasi.

Alat ini berjalan di komputer sendiri dan tidak perlu koneksi internet untuk pemeriksaan.

## Dipakai di mana
Skill ini dipakai setelah warna dasar aplikasi sudah ada, dan sebelum tampilan mulai dibuat oleh pengembang. Biasanya ada di tahap perancangan visual.

## Siapa yang memakai
- **Desainer**, untuk menyesuaikan warna dan memeriksa keterbacaannya.
- **Pengembang**, untuk mengambil hasil ekspor dan memakainya di kode.
- **Arsitek sistem**, untuk memastikan aturan desain konsisten di seluruh proyek.

## Contoh kasus
Sebuah tim sedang membuat aplikasi layanan pelanggan. Desainer sudah punya aturan warna, tetapi ragu apakah tulisan abu-abu di latar putih masih terbaca. Ia menjalankan pemeriksaan. Alat menemukan dua pasangan warna yang gagal. Tim menyetujui perbaikan otomatis, lalu mengekspor warna itu ke format yang dipakai pengembang. Hasilnya, pengembang tidak perlu menebak kode warna sendiri, dan tulisan di aplikasi terbaca dengan jelas.

## Mengapa perlu
Warna yang tidak terbaca membuat pengguna salah lihat atau cepat menyerah. Memeriksanya manual memakan waktu dan mudah terlewat. Skill ini membuat pemeriksaan cepat, dan hasilnya bisa diulang dengan cara yang sama.

## Bekerja bersama skill lain
- **design-stitch**: membuat tampilan awal dan aturan desain dari Google Stitch. Skill ini melanjutkan hasilnya.
- **tool-radian-kit-use**: memasukkan aturan desain yang sudah rapi ke dalam proyek dan ke catatan untuk AI. Skill ini dipakai setelah ekspor selesai.
- **stack-dasa-ui** atau **stack-flutter**: menulis kode tampilan yang memakai warna hasil ekspor. Skill ini tidak menebak kode warna sendiri.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Berkas aturan desain (DESIGN.md), atau berkas warna yang sudah ada.
- Warna utama dan warna netral aplikasi.
- Alat pemeriksa warna, yang harus dipasang lebih dulu di komputer.
- Tujuan ekspor, misalnya untuk Dasa UI, Tailwind, atau CSS.

**Yang didapat**
- Laporan jumlah masalah dan peringatan warna.
- Berkas aturan desain yang sudah diperbaiki, jika user menyetujuinya.
- Berkas warna hasil ekspor, siap dipakai pengembang.

## Tips dan batasan
- Simpan berkas aturan desain di Git sebelum memperbaikinya otomatis. Dengan begitu perubahan bisa dibatalkan.
- Alat ini tidak membuat tampilan lengkap atau kode komponen. Untuk itu pakai skill pengembangan yang sesuai.
- Jangan pakai skill ini untuk menyusun perintah redesign Google Stitch (pakai design-stitch), atau untuk wireframe lintas tim (pakai design-wireframe-spec).
- Saat mengambil warna dari gambar, skill ini hanya mengambil palet dan proporsi. Logo dan font tidak ikut diambil.
