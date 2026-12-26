---
name: tool-radian-kit-use
source_hash: 6f2e0b16fda6
generated: 2026-12-26
model: "claude-haiku-5-5"
---

## Singkatnya
Skill ini membantu memasang bagian aplikasi yang sudah jadi ke proyek Anda, sehingga tidak perlu menulis ulang dari nol. Bagian-bagian itu diambil dari katalog radian-kit.

## Untuk apa
- Mencari bagian siap pakai di katalog, misalnya login dengan pembagian hak akses, formulir tambah-ubah-hapus data, notifikasi kecil, catatan riwayat perubahan, pengaturan, dan otomatisasi pengujian (CI).
- Membuat rencana tertulis dulu. Rencana itu menunjukkan apa yang akan berubah.
- Memasang bagian yang disetujui ke proyek.
- Memeriksa hasil pemasangan dan melaporkan apakah proyek dalam kondisi baik.
- Membaca panduan desain proyek (DESIGN.md) sebelum membuat tampilan.

## Dipakai di mana
Dipakai di proyek aplikasi yang sudah punya berkas `kit.yaml` atau `kit.lock.toml`, atau saat proyek baru dibuat dari template. Cakupannya adalah proyek Django, FastAPI, dan Flutter. Pemakaian bisa lewat asisten AI yang terhubung ke radian-kit (jalur utama), atau lewat perintah `kit` di terminal (cadangan).

## Siapa yang memakai
- Pengembang yang membangun atau merawat aplikasi.
- Arsitek yang menentukan struktur sistem.
- Agen AI yang memimpin pekerjaan tim (lead-agent).

## Contoh kasus
Sebuah tim ingin menambahkan login dengan pembagian hak akses ke aplikasi Django yang sudah berjalan. Pengembangnya meminta asisten AI mencari bagian yang sesuai di katalog. Asisten lalu menampilkan rencana: berkas mana yang akan berubah. Pengembang membaca rencana itu dan menyetujuinya. Setelah dipasang, asisten memeriksa hasilnya dan melaporkan kondisinya. Tim tetap menjalankan pengujian sendiri. Hasilnya, fitur login tersedia tanpa menulis semuanya dari awal.

## Mengapa perlu
Bagian dari katalog mengurangi pekerjaan menulis ulang kode yang sama. Setiap perubahan lewat rencana yang bisa dibaca dan disetujui lebih dulu. Kata sandi dan kunci rahasia tidak dibaca atau disalin.

## Bekerja bersama skill lain
- **tool-radian-kit-author**: dipakai bila Anda ingin membuat bagian baru untuk katalog, bukan memasangnya.
- **tool-rakit**: dipakai untuk mengatur tiket kerja dan gerbang mutu di proyek RAKIT. Skill ini tidak mengurus hal tersebut.

## Bahan masuk dan hasil
**Yang perlu disiapkan:**
- Folder proyek, yang bisa kosong, berisi cetak biru (blueprint), atau sudah berjalan.
- Daftar kebutuhan: template atau bagian apa yang diinginkan.
- Pilihan pengaturan atau paket awal (preset), bila ada.
- Asisten AI yang sudah terhubung ke radian-kit, atau perintah `kit` yang sudah terpasang.

**Yang didapat:**
- Rencana pemasangan yang sudah disetujui.
- Bagian yang terpasang di proyek.
- Berkas pencatat versi (`kit.lock.toml`) yang diperbarui.
- Laporan pemeriksaan: sehat, perlu perhatian, atau gagal.

## Tips dan batasan
- Baca rencana sebelum menyetujuinya. Tanpa persetujuan, proyek tidak berubah.
- Jangan mengedit berkas rahasia (`.env`) atau berkas yang dikelola radian-kit secara manual. Gunakan perintah pasang atau lepas.
- Tidak cocok untuk mengelola tiket kerja atau gerbang mutu. Itu tugas tool-rakit.
- Tidak cocok untuk membuat bagian katalog baru. Pakai tool-radian-kit-author.
