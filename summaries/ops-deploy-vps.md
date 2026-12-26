---
name: ops-deploy-vps
source_hash: 3d0a44ce7117
generated: 2026-12-14
model: "claude-haiku-5-5"
---

## Singkatnya
Skill ini adalah panduan untuk memasang aplikasi web berbasis Django ke server online (VPS, yaitu server virtual yang disewa di internet) agar bisa diakses lewat alamat domain dengan aman.

## Untuk apa
- Memilih cara pasang yang sesuai dengan ukuran aplikasi dan tim.
- Menyiapkan server baru agar aman.
- Mengatur layanan supaya aplikasi tetap hidup. Bila aplikasi mati, layanan akan mencoba menyalakannya lagi.
- Mengatur gerbang web (Nginx) yang menerima pengunjung dan meneruskannya ke aplikasi, lengkap dengan gembok HTTPS.
- Menyiapkan pekerja latar belakang (Celery) untuk tugas yang berjalan sendiri tanpa menunggu pengguna.
- Membuat skrip untuk memasang versi baru dan skrip untuk kembali ke versi lama (rollback).
- Memeriksa daftar keamanan sebelum dan sesudah aplikasi online.

## Dipakai di mana
- Saat menyiapkan server baru untuk aplikasi.
- Saat memasang atau memperbarui aplikasi yang sudah online.
- Saat menyusun pengaturan layanan atau gerbang web.
- Saat memasang aplikasi lewat panel web seperti Dokploy atau Coolify.
- Saat harus memutuskan cara deploy yang paling sederhana untuk kebutuhan Anda.

## Siapa yang memakai
Terutama tim DevOps (orang yang mengurus server) dan developer. Pimpinan atau staf non-teknis dapat membaca ringkasan ini untuk memahami apa yang akan dikerjakan dan risikonya. Perintah di server tetap dijalankan oleh orang teknis.

## Contoh kasus
Sebuah tim kecil punya aplikasi pendaftaran acara berbasis Django. Mereka ingin aplikasi itu bisa diakses publik lewat domain sendiri. Mereka punya satu server VPS baru.

Dengan skill ini, asisten menyiapkan pengaturan untuk layanan aplikasi, gerbang web, dan HTTPS. Sebelum ada perintah yang dijalankan di server, tim diminta menyetujuinya terlebih dulu. Bila tersedia, tim mencoba di server percobaan (staging) lebih dulu.

Hasilnya, aplikasi online dengan gembok HTTPS. Ada halaman cek kesehatan untuk memastikan aplikasi benar-benar hidup setelah deploy. Ada juga langkah untuk kembali ke versi sebelumnya bila versi baru bermasalah.

## Mengapa perlu
- Server yang salah atur bisa dibobol. Skill ini memasang pengamanan dasar, seperti akses hanya lewat kunci, firewall, dan database yang tidak terbuka ke publik.
- Ada daftar periksa, jadi langkah penting tidak terlewat.
- Ada jalan kembali bila deploy gagal, sehingga kerusakan lebih mudah dipulihkan.
- Skill tidak menganjurkan teknologi yang terlalu rumit untuk aplikasi kecil. Kubernetes hanya dijelaskan singkat.
- Setiap perintah yang memakai hak admin harus dikonfirmasi dulu. Manusia tetap memutuskan.

## Bekerja bersama skill lain
- `stack-postgresql`: mengurus database, termasuk backup dan uji pemulihannya. Skill ini mengingatkan bahwa backup harus pernah diuji.
- `stack-object-storage`: menyimpan file unggahan (media) di layanan penyimpanan terpisah, terutama saat memakai Dokploy atau Coolify.

## Bahan masuk dan hasil
**Yang perlu disiapkan:**
- Aplikasi Django yang sudah siap dirilis
- Akses masuk aman (SSH) ke server
- Nama domain
- Persetujuan dari orang yang memegang hak admin untuk setiap perintah penting

**Yang didapat:**
- Server yang sudah diatur dengan aman
- Aplikasi yang berjalan dan tetap hidup
- Alamat web dengan HTTPS
- Skrip untuk memasang dan mengembalikan versi aplikasi
- Catatan versi dan langkah pemulihan

## Tips dan batasan
- Skill ini tidak mengurus domain (DNS) atau akun penyedia cloud. Urusan itu harus diselesaikan sendiri.
- Asisten hanya menulis konfigurasi dan skrip. Perintah di server dijalankan oleh orang teknis. Bagian yang belum diuji di server harus disebutkan secara jelas.
- Jangan bagikan isi file rahasia (kata sandi, kunci SSL, file pengaturan `.env`) dalam percakapan.
- Skill ini kurang cocok bila kebutuhan Anda adalah Kubernetes dengan banyak server dan penskalaan otomatis.
