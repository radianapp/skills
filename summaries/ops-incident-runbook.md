---
name: ops-incident-runbook
source_hash: d20741daf44f
generated: 2026-12-12
model: "default CLI"
---

## Singkatnya
Skill ini adalah panduan langkah demi langkah untuk menangani gangguan pada aplikasi web yang sedang berjalan. Tujuannya agar layanan cepat pulih tanpa merusak data, lalu mencatat pelajaran dari kejadian tersebut.

## Untuk apa
Skill ini dipakai untuk mencari tahu penyebab masalah dengan cepat dalam 5 menit, mengamankan bukti sebelum melakukan restart (menyalakan ulang sistem), dan menstabilkan aplikasi. Selain itu, skill ini membantu tim memutuskan kapan harus mengembalikan aplikasi ke versi sebelumnya serta membuat laporan kejadian yang fokus pada perbaikan sistem.

## Dipakai di mana
Skill ini digunakan saat aplikasi web yang sudah dipakai pengguna mengalami gangguan di server. Contohnya saat situs tidak bisa dibuka, terasa sangat lambat, ruang penyimpanan atau memori server penuh, atau antrean tugas latar belakang macet.

## Siapa yang memakai
Pengguna utama skill ini adalah tim pengelola server dan pengembang aplikasi. Manajer atau pemimpin tim juga memakainya untuk memahami kronologi kejadian dan rencana perbaikan dari laporan yang dihasilkan.

## Contoh kasus
Setelah pembaruan aplikasi, seorang pengembang melihat situs web perusahaannya tiba-tiba tidak bisa diakses dan memori server penuh. Ia menggunakan skill ini untuk memeriksa catatan error dan kondisi memori terlebih dahulu sebelum menyalakan ulang server. Setelah melihat masalahnya muncul tepat setelah pembaruan, ia mengembalikan aplikasi ke versi sebelumnya dengan aman. Layanan kembali normal dalam beberapa menit, lalu ia menulis laporan singkat agar kejadian serupa tidak terulang.

## Mengapa perlu
Saat sistem mati mendadak, kepanikan sering membuat orang langsung menyalakan ulang server atau menghapus file sembarangan. Tindakan itu bisa menghilangkan bukti penyebab masalah dan bahkan merusak database (tempat penyimpanan data). Skill ini menjaga urutan kerja tetap tenang, aman, dan terarah.

## Bekerja bersama skill lain
- **ops-deploy-vps:** Dipakai untuk menyiapkan server awal atau melakukan pembaruan rutin, bukan untuk menangani keadaan darurat.
- **ops-release:** Dipakai untuk mengatur rilis versi baru dan catatan perubahan setelah perbaikan selesai.

## Bahan masuk dan hasil
**Yang perlu disiapkan:**
- Gejala gangguan yang muncul (misalnya pesan error atau waktu mulai kejadian).
- Akses untuk melihat catatan aktivitas dan kondisi server, atau salinan catatan error tersebut.
- Informasi apakah ada pembaruan aplikasi yang baru saja dilakukan.

**Yang didapat:**
- Urutan langkah pemeriksaan cepat untuk menemukan sumber masalah.
- Rekomendasi tindakan perbaikan sementara atau pengembalian ke versi sebelumnya secara aman.
- Draf laporan kejadian singkat berisi kronologi, akar masalah, dan daftar perbaikan ke depan.

## Tips dan batasan
- **Tidak cocok untuk pemakaian rutin:** Jangan gunakan skill ini untuk memasang server baru atau merilis fitur biasa.
- **Butuh bukti nyata:** Ketepatan saran sangat bergantung pada catatan error dan data kondisi server yang Anda berikan.
- **Selalu butuh persetujuan:** Skill ini tidak akan menjalankan perintah berisiko seperti mematikan layanan atau menghapus data tanpa izin Anda terlebih dahulu.
