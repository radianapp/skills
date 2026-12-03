---
name: arch-db-design
source_hash: 15ae6d30d188
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini membantu merancang tempat penyimpanan data (basis data) untuk sebuah fitur. Hasilnya adalah rancangan tabel yang rapi, aman, dan punya rencana perubahan bertahap.

## Untuk apa
Data adalah aset yang paling sulit diperbaiki kalau salah sejak awal. Skill ini memastikan data disusun dengan benar dari awal.

Skill ini membantu:
- Menentukan apa saja yang perlu disimpan, seperti pelanggan, pesanan, dan pembayaran.
- Menentukan hubungan antar data, misalnya satu pesanan punya banyak barang.
- Memilih jenis isian yang tepat. Uang disimpan dengan angka yang presisi, bukan angka perkiraan. Waktu disimpan lengkap dengan zona waktunya.
- Memasang aturan penjaga di database, misalnya kolom wajib terisi, tidak boleh kembar, atau jumlah harus lebih dari nol.
- Menentukan "daftar isi" (indeks) agar pencarian data cepat, sesuai pencarian yang benar-benar sering dilakukan.
- Menyiapkan cara menghapus data yang bisa dipulihkan, catatan riwayat perubahan, dan pemisahan data antar pelanggan atau perusahaan.
- Menyusun rencana mengubah struktur data yang sudah dipakai, tanpa layanan harus berhenti.

## Dipakai di mana
- Saat merancang tabel untuk fitur yang menyimpan data baru.
- Saat mengganti nama atau jenis isian data yang sudah berjalan.
- Saat memecah satu tabel besar menjadi beberapa tabel.
- Saat bingung "perlu daftar isi (indeks) apa?".

## Siapa yang memakai
- Arsitek sistem.
- Pengembang (developer).
- Insinyur data.

Manajer dan staf non-teknis bisa ikut membaca hasilnya. Gambar hubungan antar data di dalamnya membantu diskusi dengan tim teknis.

## Contoh kasus
Sebuah tim akan membuat fitur pemesanan. Setiap pesanan punya banyak barang, pembayaran, dan riwayat status.

Tim meminta skill ini merancangnya. Skill lebih dulu mencatat apa saja yang disimpan dan aturan bisnis yang harus selalu benar. Lalu skill menggambar hubungan antar data dan menulis rancangan tabelnya.

Jumlah pembayaran dipastikan tidak boleh nol atau minus. Status pembayaran hanya boleh berisi nilai yang sudah ditentukan. Riwayat status disimpan di tempat terpisah.

Hasilnya, data yang salah sulit masuk. Tim juga punya rencana jelas bila nanti struktur harus diubah.

## Mengapa perlu
- Data yang salah susah dibereskan setelah sudah dipakai.
- Aturan penjaga di database tetap bekerja walau data masuk lewat jalur lain, seperti skrip atau layanan lain.
- Perubahan bertahap menjaga layanan tetap jalan. Mengganti nama isian langsung di sistem yang hidup bisa merusak aplikasi yang sedang berjalan.
- Rencana jalan mundur menyelamatkan tim bila ada yang salah.

## Bekerja bersama skill lain
- `stack-postgresql`: dipakai setelah rancangan selesai, untuk mempercepat pencarian data yang lambat dan mengatur server.
- `arch-adr`: mencatat keputusan penting yang diambil saat merancang, beserta alasannya.
- `ops-runbook`: memuat langkah operasional, seperti cadangan data dan uji pemulihan, sebelum perubahan dijalankan.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Kebutuhan fitur dan alur data.
- Pola pencarian data yang paling sering dipakai.
- Rancangan tabel yang sudah ada, bila ini perubahan.

**Yang didapat**
- Gambar hubungan antar data (dalam bentuk teks).
- Rancangan tabel yang siap dipakai tim teknis.
- Rencana "daftar isi" (indeks) beserta alasannya.
- Rencana perubahan bertahap, rencana jalan mundur, dan daftar risiko.

## Tips dan batasan
- Siapkan perkiraan jumlah data. Skill ini akan menandainya sebagai perkiraan, bukan angka pasti.
- Skill ini belum diuji dengan agen sungguhan dan masih berstatus draf. Hasilnya perlu ditinjau manusia.
- Contoh rancangan ditulis untuk PostgreSQL. Untuk mesin database lain, perlu disesuaikan.
- Tidak cocok untuk memperbaiki pencarian yang lambat atau mengatur server. Untuk itu pakai `stack-postgresql`.
- Tidak menggantikan ahli database untuk kebutuhan besar, seperti membagi data ke banyak server, replikasi, atau gudang data.
