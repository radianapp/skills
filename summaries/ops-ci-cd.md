---
name: ops-ci-cd
source_hash: 036508fabe39
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini membantu merancang dan memeriksa jalur kerja otomatis yang menguji, membangun, dan merilis aplikasi. Fokusnya: jalur itu cepat, rapi, dan aman dari kebocoran kata sandi.

## Untuk apa
Tim software sering memakai "jalur otomatis" (disebut pipeline CI/CD). Jalur ini menjalankan pemeriksaan kode, tes, dan pengiriman aplikasi tanpa perlu dikerjakan satu per satu oleh manusia.

Jalur ini berjalan dengan kunci akses milik tim. Kalau salah atur, kata sandi bisa bocor. Kode orang asing juga bisa ikut berjalan dengan hak penuh.

Skill ini membantu dua hal:
- Membuat jalur otomatis baru, lengkap dengan tahapan yang urut.
- Memeriksa jalur yang sudah ada, lalu melaporkan bagian yang berisiko.

Tahapan yang disarankan:
1. Cek kerapian kode (cepat, jadi gagal lebih awal).
2. Jalankan tes.
3. Cek keamanan: pustaka pihak lain dan kata sandi yang tak sengaja tertulis.
4. Bangun paket aplikasi.
5. Kirim ke tahap uji coba secara otomatis.
6. Kirim ke pemakai sungguhan setelah ada persetujuan manual.

## Dipakai di mana
- Saat membuat atau mengubah berkas jalur otomatis, misalnya di GitHub Actions atau GitLab CI.
- Saat jalur terasa lambat atau hasil tesnya kadang lulus, kadang gagal tanpa sebab jelas.
- Saat ada permintaan "otomatiskan tes dan pengiriman aplikasi".
- Saat meninjau berkas jalur milik orang lain.

Contoh YAML (format berkas pengaturan) di dalam skill mengikuti GitHub Actions. Platform lain perlu disesuaikan.

## Siapa yang memakai
Peran yang tercantum di skill: tim DevOps (pengelola jalur kerja dan server), developer (penulis kode), dan insinyur keamanan.

Manajer dan staf non-teknis tidak perlu menjalankannya. Mereka cukup tahu hasilnya: ada persetujuan manual sebelum rilis, dan ada daftar risiko yang jelas.

## Contoh kasus
Sari adalah developer di tim kecil. Aplikasi timnya dites dan dikirim secara manual. Pernah ada kata sandi yang tak sengaja terlihat di catatan proses.

Sari meminta agen AI memakai skill ini. Agen mendata perintah tes dan target pengiriman. Lalu agen menyusun jalur otomatis: cek kode, tes, cek keamanan, bangun paket.

Kata sandi hanya diambil dari tempat penyimpanan rahasia milik platform. Nilainya tidak pernah dicetak ke catatan. Pengiriman ke pemakai sungguhan baru jalan setelah atasan menyetujui.

Hasilnya, tim punya jalur yang jelas, aman, dan bisa dikembalikan ke versi sebelumnya bila ada masalah.

## Mengapa perlu
- Mencegah kebocoran kata sandi lewat catatan atau berkas pengaturan.
- Mencegah kode dari pihak luar berjalan dengan hak penuh.
- Membuat rilis ke pemakai sungguhan lewat persetujuan, bukan otomatis tanpa kontrol.
- Menghemat waktu karena tes dan pengiriman berjalan sendiri.
- Memberi jalan kembali ke versi lama bila rilis bermasalah.

## Bekerja bersama skill lain
- **ops-deploy-vps**: menangani langkah mengirim aplikasi ke server itu sendiri. Skill ini hanya merancang jalurnya.
- **ops-release**: menangani rilis dan pencatatan versi setelah jalur selesai.
- **qa-quality-gate**: menentukan syarat kualitas yang harus lolos. Skill ini hanya memasangnya di jalur.
- **ops-runbook**: dirujuk untuk panduan mengembalikan ke versi lama.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Kode aplikasi beserta perintah untuk tes dan membangun paketnya.
- Tujuan pengiriman aplikasi.
- Berkas jalur otomatis yang sudah ada, bila ada.
- Nama kata sandi yang dibutuhkan (nama saja, bukan isinya).
- Nama orang yang berhak menyetujui rilis ke pemakai sungguhan.

**Yang didapat**
- Berkas jalur otomatis yang siap dipakai.
- Ringkasan keputusan: tahapan, pintu persetujuan, hak akses, dan kata sandi.
- Daftar risiko yang masih tersisa.
- Daftar hal yang belum bisa dipastikan.

## Tips dan batasan
- Skill ini tidak menjalankan jalur sungguhan. Ia juga tidak mengisi kata sandi di platform. Orang yang berwenang harus mengisinya sendiri.
- Skill ini masih berstatus draf. Belum diuji bersama agen AI sungguhan.
- Tidak cocok untuk langkah pemasangan ke server (pakai ops-deploy-vps) atau untuk menentukan standar kualitas (pakai qa-quality-gate).
- Bagian yang tidak bisa dipastikan, misalnya kode versi alat pihak lain, harus dilaporkan apa adanya. Jangan dikarang.
