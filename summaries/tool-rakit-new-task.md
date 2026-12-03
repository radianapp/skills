---
name: tool-rakit-new-task
source_hash: 30efe22160cc
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini membantu menyusun tiket (kartu tugas) baru untuk RAKIT dari sebuah ide atau cerita kebutuhan pengguna. Tiket dirapikan, dicek dulu, lalu didaftarkan ke daftar pekerjaan (backlog) RAKIT.

## Untuk apa
Sebuah ide sering terlalu kabur untuk langsung dikerjakan. Skill ini mengubahnya menjadi tiket yang jelas:

- Judul singkat.
- Syarat lolos yang bisa dijawab "ya" atau "tidak".
- Batas area kerja: bagian mana yang boleh disentuh dan mana yang dilarang.
- Daftar langkah kerja yang bisa dicek satu per satu.

Setelah itu tiket didaftarkan ke daftar pekerjaan RAKIT. Pendaftaran hanya dilakukan setelah hasilnya diperlihatkan lebih dulu.

## Dipakai di mana
Dipakai di proyek yang dikelola dengan RAKIT. Skill ini jalan saat Anda mengetik `/rakit-new-task`, meminta "buat tiket RAKIT", atau meminta "daftarkan story ke backlog RAKIT". Waktu yang paling pas adalah setelah cerita kebutuhan pengguna (user story) siap dikerjakan.

## Siapa yang memakai
- Pemilik produk (product owner) yang menentukan apa yang perlu dikerjakan.
- Pengembang (developer) yang akan mengerjakan tiket.
- Agen AI pemimpin (lead agent) yang membantu menyiapkan tiket.

## Contoh kasus
Sari adalah pemilik produk. Cerita kebutuhan "US-003" sudah siap. Isinya: pelanggan bisa mengunduh bukti pembayaran.

Sari meminta agen AI mendaftarkannya ke RAKIT. Agen mengambil judul dan syarat lolos dari cerita itu. Agen menetapkan batas area kerja: hanya bagian bukti pembayaran yang boleh diubah, sedangkan pengaturan produksi dilarang. Agen lalu menuliskan langkah kerja di berkas TASKS.md.

Sebelum menyimpan, agen menunjukkan pratinjau kepada Sari. Sari setuju. Agen mendaftarkan tiket dan melaporkan kode tiket yang terbentuk. Tim bisa langsung mengambil tiket itu.

## Mengapa perlu
Tiket yang kabur membuat pekerjaan melebar dan sulit dicek. Dengan skill ini, satu tiket hanya berisi satu hasil yang bisa diuji. Batas area kerja yang sempit menjaga bagian lain dari kekeliruan. Pratinjau lebih dulu mencegah salah daftar. Laporan akhir juga jujur: bila tiket belum benar-benar masuk ke server, skill mengatakannya apa adanya.

## Bekerja bersama skill lain
- **tool-rakit:** skill dasar RAKIT yang harus ada lebih dulu, termasuk aturan menjaga rahasia.
- **tool-rakit-claim-ticket:** langkah berikutnya, yaitu mengambil tiket untuk dikerjakan.
- **product-user-story:** menyiapkan cerita kebutuhan pengguna yang menjadi bahan tiket.
- **product-prd:** disarankan lebih dulu bila idenya besar dan belum punya dokumen kebutuhan produk.
- **agent-ask-human:** dipakai untuk bertanya kepada Anda bila idenya masih kurang jelas.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Sebuah ide atau cerita kebutuhan pengguna (misalnya US-003).
- Nama modul atau bagian produk yang terkait.
- Akses RAKIT yang sudah terpasang, agar tiket bisa terdaftar di server.

**Yang didapat**
- Daftar langkah kerja di berkas TASKS.md.
- Draf tiket di daftar pekerjaan RAKIT.
- Laporan berisi kode tiket dan status pendaftaran.

## Tips dan batasan
- Satu tiket untuk satu hasil. Jika ide punya lebih dari satu fokus, pecah menjadi beberapa tiket.
- Skill ini tidak menulis dokumen kebutuhan produk atau cerita kebutuhan pengguna yang lengkap. Untuk itu pakai skill lain.
- Skill ini tidak cocok bila proyek tidak memakai RAKIT.
- Tanpa akses RAKIT yang terpasang, hanya berkas lokal yang berubah. Tiket tidak masuk ke server. Skill akan menyampaikan hal ini.
- Batas area kerja tidak bisa diisi lewat perintah di skill ini. Batas itu diatur di Web Console (layar pengelolaan RAKIT) atau di tiketnya.
