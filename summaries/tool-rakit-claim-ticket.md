---
name: tool-rakit-claim-ticket
source_hash: 272aeb295401
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini membantu asisten AI "mengambil" satu tiket pekerjaan dari daftar tugas RAKIT, lalu mulai mengerjakannya dengan aman. Tiket itu dikunci atas nama si pengambil, supaya tidak ada pihak lain yang mengerjakan hal yang sama.

## Untuk apa
Dalam satu proyek, sering ada beberapa asisten AI yang bekerja bersamaan. Tanpa aturan, dua asisten bisa mengerjakan tugas yang sama atau saling menimpa pekerjaan.

Skill ini mengatur langkah awalnya:
- Asisten mengambil tiket dan mendapat "kunci pinjam" (lease). Kunci ini berlaku 30 menit dan harus diperpanjang selama bekerja.
- Asisten membaca batasan kerja: folder mana yang boleh disentuh dan mana yang dilarang.
- Asisten membaca syarat tiket dianggap selesai.
- Asisten menyusun daftar langkah, lalu mengerjakannya. Untuk tiap syarat, tes dibuat lebih dulu, baru pekerjaannya.

## Dipakai di mana
Di proyek yang memakai RAKIT, yaitu sistem pembagian tiket kerja untuk asisten AI. Skill ini dipakai saat pekerjaan tiket akan dimulai. Pemicunya misalnya perintah "kerjakan tiket W-001" atau `/rakit` diikuti nomor tiket. Skill ini juga dipakai saat beberapa asisten bekerja berbarengan.

## Siapa yang memakai
- Pengembang (developer) yang meminta asisten AI mengerjakan tiket.
- Asisten utama yang membagi tugas ke asisten lain (lead agent).

Manajer dan staf tidak menjalankannya langsung. Mereka bisa memakai hasilnya, yaitu tiket yang jelas pemegangnya.

## Contoh kasus
Dina adalah pengembang di tim yang memakai tiga asisten AI sekaligus. Ia ingin tiket W-001, yaitu perbaikan halaman laporan, segera dikerjakan.

Dina menulis "kerjakan tiket W-001". Asisten mengajukan klaim ke server RAKIT dan server mengonfirmasi. Asisten lalu membaca isi tiket dan merangkumnya untuk Dina: judul, folder yang boleh diubah, dan syarat selesai. Setelah itu ia menyusun daftar langkah dan mulai bekerja.

Beberapa menit kemudian asisten kedua mencoba mengambil tiket yang sama. Server menolak, jadi pekerjaan Dina tidak tertimpa. Hasilnya, W-001 selesai tanpa bentrok dan tanpa kerja ganda.

## Mengapa perlu
- Mencegah dua asisten mengerjakan tiket yang sama.
- Menjaga asisten tetap di folder yang diizinkan, sehingga bagian lain proyek aman.
- Membuat hasil mudah dicek, karena kerja mengikuti syarat selesai yang tertulis.
- Mengamankan data rahasia. Asisten dilarang membuka atau mengirim kata sandi dan token.
- Tidak membiarkan asisten menebak. Jika syarat tiket tidak jelas, asisten bertanya dulu kepada manusia.

## Bekerja bersama skill lain
- **tool-rakit**: skill dasar yang wajib ada lebih dulu, memuat aturan umum RAKIT.
- **tool-rakit-new-task**: membuat tiket baru. Skill ini hanya mengambil tiket yang sudah ada.
- **tool-rakit-ask-human**: dipakai untuk bertanya kepada manusia saat ada pilihan tiket, syarat yang kurang jelas, atau kunci pinjam hilang.
- **tool-rakit-sync-progress**: langkah berikutnya, melaporkan kemajuan kerja.
- **tool-rakit-verify**: langkah berikutnya, memeriksa hasil kerja.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Nomor tiket, misalnya W-001. Jika tidak ada, asisten menampilkan pilihan dan Anda yang memilih.
- Proyek RAKIT yang sudah terpasang dan terhubung.
- Kunci akses (token) yang masih berlaku.

**Yang didapat**
- Tiket yang terkunci atas nama asisten.
- File instruksi kerja tiket (`.rakit/PROMPT.md`).
- Ringkasan batasan folder dan syarat selesai.
- Daftar langkah kerja di `TASKS.md`.
- Laporan serah terima yang menyebut hasil klaim: terkonfirmasi, luring, ditolak, batas paralel, atau masalah token.

## Tips dan batasan
- Asisten tidak memilih tiket sendiri. Anda yang memutuskan.
- Jika klaim ditolak, asisten berhenti dan melapor. Ia tidak memaksa atau mengulang.
- Jika koneksi terputus, tiket hanya terikat di komputer lokal dan bisa diambil asisten lain. Asisten akan memberi tahu Anda.
- Jika kunci pinjam hilang di tengah jalan, asisten berhenti dan bertanya kepada Anda.
- Tidak cocok untuk membuat tiket baru. Untuk itu pakai tool-rakit-new-task.
