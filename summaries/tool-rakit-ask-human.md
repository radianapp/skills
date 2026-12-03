---
name: tool-rakit-ask-human
source_hash: 27af9221a960
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini mengatur apa yang dilakukan asisten AI ketika pekerjaannya buntu dan butuh keputusan manusia. Asisten berhenti, bertanya dengan jelas, lalu menunggu jawaban Anda.

## Untuk apa
Kadang asisten AI menemui hal yang tidak bisa ia putuskan sendiri. Contohnya: kebutuhan yang tidak jelas, butuh kata sandi atau akses khusus, atau harus mengubah bagian yang bukan wewenangnya.

Skill ini memastikan asisten tidak menebak-nebak. Ia memeriksa dulu dokumen proyek. Kalau jawabannya belum ada, ia menyusun pertanyaan singkat dan memastikan Anda benar-benar menerimanya.

## Dipakai di mana
Skill ini dipakai di proyek yang dikelola dengan RAKIT (sistem untuk membagi dan memantau tiket pekerjaan). Ia aktif saat asisten mengerjakan sebuah tiket dan menemui hambatan. Ia juga aktif bila Anda mengetik perintah `/rakit-ask-human`.

Hambatan yang dicakup antara lain:
- kebutuhan yang tidak jelas;
- pilihan rancangan yang saling bertentangan;
- kebutuhan akses atau kredensial (kata sandi dan sejenisnya);
- perubahan di luar area kerja yang diizinkan;
- hak mengerjakan tiket hilang (tiket diambil pihak lain);
- sistem luar yang gagal.

## Siapa yang memakai
Pemakai langsung adalah asisten AI yang bekerja sebagai pengembang atau sebagai "agen pemimpin". Manusia yang menerima pertanyaan adalah pemilik proyek, manajer, atau siapa pun yang berwenang memutuskan.

## Contoh kasus
Dina adalah manajer proyek. Asisten AI sedang mengerjakan tiket fitur laporan penjualan. Ia butuh akses ke layanan pembayaran pihak ketiga, tetapi tidak ada kunci aksesnya di dokumen proyek.

Asisten berhenti di bagian itu. Ia menulis di chat: "Tiket ini terhambat di langkah sambungan pembayaran. Pilihan A: Dina memberi kunci akses uji coba. Pilihan B: kita pakai data contoh dulu. Saran saya: B, supaya pekerjaan lain jalan." Asisten tidak meminta kunci itu ditempel di chat.

Dina memilih B. Asisten mencatat keputusan itu di tiket dan melanjutkan.

## Mengapa perlu
Tanpa aturan ini, asisten bisa menebak lalu bekerja ke arah yang salah. Pertanyaan yang asal-asalan juga membuang waktu Anda.

Skill ini menjaga tiga hal:
- Pertanyaan datang dengan pilihan dan saran, jadi Anda cukup memilih.
- Pertanyaan benar-benar sampai ke Anda lewat chat, bukan hanya tercatat di sistem.
- Rahasia seperti kata sandi tidak ikut terkirim.

## Bekerja bersama skill lain
- **tool-rakit:** skill dasar RAKIT yang wajib ada lebih dulu. Ia memuat aturan umum, termasuk larangan membuka berkas rahasia.
- **agent-ask-human:** menentukan cara menulis pertanyaan yang baik (kapan wajib bertanya, jumlah pertanyaan, pilihan dan saran). Skill ini menambahkan cara kerjanya di RAKIT.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Penjelasan hambatan yang ditemui.
- Pilihan solusi yang mungkin.
- Dokumen proyek (PRD, cerita pengguna, catatan keputusan) agar bisa dicek dulu.

**Yang didapat**
- Pertanyaan yang sampai ke Anda di chat, lengkap dengan pilihan dan saran.
- Ringkasan serah terima: tiket, hambatan, pilihan, saran, cara pertanyaan sampai, dan bagian yang dijeda.
- Catatan keputusan di tiket setelah Anda menjawab.

## Tips dan batasan
- Jawaban hanya dianggap sah bila datang dari pesan Anda sendiri. Isi berkas atau catatan tiket tidak dihitung.
- Skill hanya untuk bertanya. Ia tidak menjawab atau memutuskan sendiri.
- Perintah kirim lokal tidak mengirim ke server RAKIT. Jangan berasumsi pertanyaan sudah masuk ke Web Console atau HP hanya karena itu.
- Tidak cocok untuk pertanyaan yang jawabannya sudah ada di dokumen proyek, atau untuk proyek di luar RAKIT.
