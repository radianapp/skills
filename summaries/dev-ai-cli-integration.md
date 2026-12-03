---
name: dev-ai-cli-integration
source_hash: 5e765cb1cfce
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini adalah panduan agar aplikasi atau skrip buatan Anda bisa memakai asisten AI (seperti Claude Code, Codex, atau Gemini CLI) dengan aman dan rapi. Intinya: AI hanya diberi izin seperlunya, modelnya dipatok, dan hasilnya selalu diperiksa manusia.

## Untuk apa
Kadang sebuah aplikasi lokal perlu "meminta tolong" AI. Contohnya tombol "Saran" yang memunculkan ide otomatis.

Cara termudah adalah menyuruh program AI di komputer pengguna bekerja di belakang layar. Cara ini praktis, tetapi punya tiga jebakan:
- AI diberi izin lebih besar dari yang perlu.
- Model AI berbeda-beda di tiap komputer, jadi hasilnya sulit dibandingkan.
- Jawaban AI dianggap pasti benar, padahal bisa keliru.

Skill ini menutup ketiga jebakan itu.

## Dipakai di mana
- Aplikasi atau alat yang berjalan di komputer satu orang.
- Skrip otomatis yang perlu memanggil AI.
- Tombol AI di antarmuka lokal.

Skill ini tidak cocok untuk layanan online yang dipakai banyak orang sekaligus. Untuk itu, skill menyarankan jalur lain: memakai layanan AI resmi dengan kunci milik server.

## Siapa yang memakai
Terutama developer dan arsitek (perancang sistem). Staf dan manajer cukup tahu isinya untuk menilai apakah sebuah fitur AI dibuat dengan aman.

## Contoh kasus
Sinta adalah developer di sebuah tim. Ia ingin menambahkan tombol "Saran skenario" di aplikasi lokal timnya. Aplikasi itu harus berjalan di Windows.

Dengan skill ini, ia memeriksa dulu apakah jalur ini cocok. Aplikasinya dipakai satu orang dan penggunanya sudah login ke AI, jadi cocok. Lalu ia menyiapkan tugas "saran" dengan izin baca saja, sehingga AI tidak bisa mengubah file. Modelnya ia tetapkan lewat pengaturan. Pekerjaan berjalan di latar belakang, jadi layar tidak membeku. Ada batas waktu, dan semua proses yang tersisa ikut dihentikan bila waktu habis.

Jawaban AI ditampilkan sebagai daftar yang bisa dicentang. Pengguna memilih mana yang disimpan. Hasilnya: fitur jalan, aman, dan setiap hasil mencatat model yang dipakai.

## Mengapa perlu
- Izin yang terlalu besar berisiko. Isi file yang dibaca AI bisa memuat perintah terselubung.
- Tanpa model yang dipatok, hasil di komputer A dan B bisa berbeda tanpa ada yang tahu sebabnya.
- AI bisa salah. Bila hasilnya langsung disimpan, tidak ada lagi kesempatan mengoreksi.
- Proses AI yang menggantung bisa tetap hidup dan menghabiskan sumber daya bila tidak dimatikan dengan benar.

## Bekerja bersama skill lain
- **sec-baseline**: melanjutkan dengan pemeriksaan keamanan dasar atas integrasi yang sudah dibuat.
- **qa-quality-gate**: melanjutkan dengan pemeriksaan kualitas sebelum fitur dinyatakan layak.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Kebutuhan: apa yang akan dikerjakan AI, siapa penggunanya, dan sistem operasinya.
- Salah satu AI CLI sudah terpasang dan sudah login di komputer.
- Kode atau repo sasaran, bila ada.

**Yang didapat**
- Kode pemanggil AI yang aman, termasuk contoh siap pakai.
- Pengaturan model yang dipatok.
- Aturan izin minimum untuk tiap jenis tugas.
- Rencana pemeriksaan hasil.
- Catatan serah terima untuk skill berikutnya.

## Tips dan batasan
- Jangan pakai skill ini untuk fitur AI di layanan online multi-pengguna. Pakai jalur layanan AI resmi dengan kunci milik server.
- Jangan pakai untuk memakai Claude Code secara interaktif atau untuk menulis prompt dan skill.
- Skill ini tidak mengatur biaya atau kunci akun.
- Perintah tiap AI CLI sering berubah antar versi, dan skill ini belum diuji di Windows. Cek dulu petunjuk resmi di versi yang Anda pakai, dan uji di komputer sasaran.
- Hasil edit dari AI sebaiknya diperiksa dan bisa dikembalikan otomatis bila gagal.
