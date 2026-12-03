---
name: tool-rakit-release
source_hash: 9063912f9605
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini membantu memeriksa apakah sebuah produk di RAKIT sudah layak dirilis ke pemakai. Ia juga menyiapkan nomor versi dan catatan perubahan, lalu menutup tiket kerja bila pengguna menyetujui.

## Untuk apa
Sebelum produk dilepas, ada banyak hal yang harus dicek. Skill ini memastikan tidak ada yang terlewat.

Yang dicek:
- Semua pekerjaan (tiket) dalam rilis sudah lulus pemeriksaan dan diuji oleh calon pemakai.
- Tidak ada masalah keamanan yang masih terbuka.
- Nomor versi baru dibuat dengan aturan yang jelas.
- Catatan perubahan (daftar apa yang baru, berubah, diperbaiki, dan menyangkut keamanan) ditulis.
- Hasil jadi produk (paket yang siap dipasang) sudah diperiksa.

Di akhir, skill memberi daftar periksa. Produk dinyatakan siap hanya bila semua butir lulus.

## Dipakai di mana
Dipakai di proyek yang dikelola dengan RAKIT. Skill ini dipanggil di tahap akhir, tepat sebelum produk diluncurkan. Tahap ini disebut "gerbang G3".

Pengguna bisa memintanya dengan perintah `/rakit-release` atau kalimat biasa. Contohnya "siapkan rilis", "naikkan versi", "tutup tiket G3", atau "cek kesiapan produksi".

## Siapa yang memakai
- Pengembang yang menyiapkan rilis.
- Tim yang mengurus server dan peluncuran.
- Agen AI pemimpin yang mengoordinasi pekerjaan.

Manajer dan staf tidak perlu menjalankannya. Mereka cukup membaca hasil daftar periksanya.

## Contoh kasus
Bu Rina memimpin tim yang akan merilis versi baru aplikasi internal. Ia meminta agen AI, "Siapkan rilis 1.4.0."

Agen memeriksa semua tiket dan menemukan satu yang belum lulus uji. Rilis ditahan dan agen menyebut tiket mana penyebabnya.

Tim memperbaiki tiket itu. Agen memeriksa ulang dan tidak menemukan masalah keamanan. Ia menilai isi rilis hanya fitur baru yang tidak merusak fitur lama, jadi nomor 1.4.0 sudah tepat. Agen menulis catatan perubahan dan memeriksa paket aplikasinya. Bu Rina menerima daftar periksa yang semuanya lulus.

Setelah itu Bu Rina meminta tiket ditutup, dan agen menjalankannya. Hasilnya: rilis siap, catatannya rapi, dan tiket selesai.

## Mengapa perlu
Rilis yang terburu-buru sering membawa masalah. Pekerjaan belum selesai, celah keamanan masih ada, atau nomor versi keliru.

Skill ini memaksa semua pemeriksaan dilakukan berurutan dan hasilnya dilaporkan apa adanya. Penutupan tiket, yang tidak bisa ditarik kembali dari skill ini, hanya dilakukan atas persetujuan manusia.

## Bekerja bersama skill lain
- `tool-rakit`: dasar yang harus ada lebih dulu, berisi aturan umum bekerja dengan RAKIT.
- `sec-baseline`: acuan untuk pemeriksaan keamanan.
- `ops-release`: dipakai setelah ini untuk rilis bertahap dan cara mundur bila ada masalah.
- `ops-deploy-vps`: yang menangani peluncuran ke server. Skill ini sendiri tidak melakukannya.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Nomor versi yang diinginkan (boleh kosong, nanti skill yang menyarankan).
- Daftar tiket yang masuk rilis.
- Akses ke RAKIT (alamat dan kunci masuk) bila ingin tiket ditutup.

**Yang didapat**
- Nomor versi baru yang sudah diperbarui di semua berkas.
- Catatan perubahan (`CHANGELOG.md`).
- Daftar periksa gerbang G3.
- Ringkasan akhir: versi, lulus atau tertahan, hasil penutupan tiket, dan tiket lain yang terbuka kuncinya.

## Tips dan batasan
- Skill ini tidak meluncurkan produk ke server. Untuk itu pakai `ops-release` dan `ops-deploy-vps`.
- Penutupan tiket hanya dijalankan bila pengguna memintanya. Pengesahan tahap sebelumnya (G2) juga hanya boleh atas persetujuan jelas untuk tiket itu.
- Bila nomor versi dari pengguna tidak cocok dengan isi rilis, skill akan menunjukkan selisihnya dan meminta konfirmasi.
- Tidak cocok untuk proyek di luar RAKIT, atau bila yang dibutuhkan hanya peluncuran ke server.
