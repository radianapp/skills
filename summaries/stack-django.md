---
name: stack-django
source_hash: e2102cd326ea
generated: 2026-12-02
model: "default CLI"
---

## Singkatnya
Skill ini adalah panduan kerja untuk membangun aplikasi web dengan Django 6 (kerangka kerja pembuat situs web) secara rapi, aman, dan seragam. Isinya mencakup cara menyusun proyek, mengamankan aplikasi, memperbarui versi lama, dan memasangnya di server.

## Untuk apa
Aplikasi web yang dibuat tanpa aturan sering berantakan. Setiap pembuat menulis dengan gayanya sendiri, dan orang berikutnya sulit meneruskan.

Skill ini memberi aturan main yang sama. Contohnya:
- Aturan tentang di mana kode ditaruh.
- Cara menyimpan data.
- Cara membuat halaman dan formulir.
- Daftar periksa keamanan.
- Langkah memasang aplikasi di server (server virtual yang disewa).

Skill ini juga menjelaskan cara memindahkan aplikasi lama (Django 5.2) ke versi 6.

## Dipakai di mana
- Saat membuat aplikasi web baru atau menambah fitur ke aplikasi yang sudah ada.
- Saat mengubah pengaturan aplikasi.
- Saat menyiapkan paket pemasangan di server, dengan Docker (cara membungkus aplikasi agar jalan sama di mana saja) atau cara biasa.
- Saat menaikkan versi aplikasi lama.
- Saat memeriksa struktur proyek yang sudah ada.

Skill ini khusus untuk aplikasi yang halamannya disusun di sisi server.

## Siapa yang memakai
Pemakai langsungnya adalah pengembang (programmer) dan perancang sistem (arsitek). Biasanya AI asisten pemrograman yang membacanya, lalu bekerja sesuai aturannya.

Staf dan manajer tidak perlu membukanya. Mereka merasakan hasilnya: aplikasi yang lebih konsisten, lebih aman, dan lebih mudah dirawat.

## Contoh kasus
Bu Rina mengelola tim kecil yang membutuhkan aplikasi artikel internal. Pengembangnya meminta asisten AI menambah fitur "artikel" dan memasangnya di server perusahaan.

Dengan skill ini, asisten menaruh data, logika, dan tampilan di tempat yang tepat. Formulir memeriksa isian sebelum data diproses. Daftar periksa keamanan dijalankan, termasuk kunci rahasia yang tidak ditulis di kode.

Asisten lalu menyiapkan berkas pemasangan. Perintah di server dijalankan pengembang sendiri, setelah menimbang isinya.

Hasilnya, aplikasi berjalan sesuai standar. Bila Bu Rina berganti pengembang, orang baru mudah mengerti susunannya.

## Mengapa perlu
- **Konsisten**: semua proyek mengikuti pola yang sama.
- **Aman sejak awal**: pengamanan menjadi bawaan, bukan tambahan di akhir.
- **Hemat waktu**: pengembang tidak perlu menimbang ulang hal dasar setiap kali.
- **Mudah diteruskan**: orang lain bisa melanjutkan pekerjaan tanpa menebak-nebak.
- **Pemasangan tertib**: urutan langkah di server sudah ditetapkan, sehingga risiko salah berkurang.

## Bekerja bersama skill lain
- **stack-drf**: untuk jalur data antar-sistem (REST API). Skill ini sendiri tidak mengurusnya.
- **stack-celery**: untuk pekerjaan latar belakang, misalnya kirim email massal atau tugas terjadwal.
- **ops-deploy-vps**: untuk memasang aplikasi di server dengan cara biasa (tanpa Docker) dan mengamankan server.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Proyek Django yang sedang dikerjakan.
- Penjelasan fitur yang diinginkan.
- Aturan khusus proyek bila ada (aturan itu didahulukan dari skill ini).

**Yang didapat**
- Kode Django yang mengikuti pola skill, disertai pengujian (test).
- Berkas pemasangan Docker bila diminta.
- Daftar periksa keamanan dan langkah pemasangan yang jelas.

## Tips dan batasan
- Bacalah bagian yang relevan saja. Panduan detailnya dipisah per topik.
- Skill ini tidak menggantikan aturan proyek. Bila aturan proyek berbeda, aturan proyek yang menang.
- Sebelum menaikkan versi, pastikan semua paket tambahan mendukung versi baru. Contohnya, `django-celery-beat` per Desember 2026 belum mendukung Django 6.1.
- **Tidak cocok** untuk membuat jalur data antar-sistem (pakai stack-drf), pekerjaan latar belakang (pakai stack-celery), atau proyek yang tidak memakai Django.
- Perintah di server selalu dijalankan oleh pengguna. Asisten hanya menyiapkan berkas dan perintahnya.
