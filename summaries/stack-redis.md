---
name: stack-redis
source_hash: 18b5cd284e53
generated: 2026-12-27
model: "claude-haiku-5-5"
---

## Singkatnya
Skill ini membantu menyiapkan Redis, penyimpanan data yang cepat, agar beberapa aplikasi di satu server bisa berjalan tanpa saling mengganggu pekerjaan di belakang layar. Skill ini juga membantu mencari penyebab pekerjaan yang macet.

## Untuk apa
- Menyiapkan Redis untuk dua hal: **cache** (salinan data sementara agar halaman lebih cepat terbuka) dan **antrean tugas** (daftar pekerjaan berat yang dikerjakan di belakang layar).
- Memisahkan tiap aplikasi di satu server supaya antreannya tidak tertukar.
- Menutup akses Redis dari internet agar tidak bisa dibuka orang luar.
- Memeriksa apakah sistem sehat dan mencari sebab tugas yang tertahan.

## Dipakai di mana
Skill ini dipakai untuk aplikasi web yang dibangun dengan Django dan Celery (alat pengerjaan tugas di belakang layar). Cocok untuk server sewaan di internet (VPS), baik yang hanya menjalankan satu aplikasi maupun beberapa aplikasi sekaligus. Dipakai saat menyiapkan server baru, merapikan server yang sudah ada, atau saat ada pekerjaan yang tidak kunjung selesai.

## Siapa yang memakai
Pengembang aplikasi, tim operasional yang mengurus server, dan arsitek sistem. Staf non-teknis tidak perlu menjalankannya sendiri, tetapi perlu tahu bahwa skill ini ada agar layanan tetap stabil.

## Contoh kasus
Sebuah tim punya tiga aplikasi di satu server: toko online, pendaftaran, dan laporan. Ketiganya memakai satu Redis dengan pengaturan standar. Pekerja (worker) aplikasi laporan mengambil tugas milik aplikasi toko. Karena tidak mengenal tugas itu, ia membuangnya diam-diam. Akibatnya, pesanan di aplikasi toko tertahan dengan status "menunggu" selamanya, padahal situsnya tetap terlihat normal.

Dengan skill ini, tiap aplikasi diberi jalur antrean, nomor penyimpanan, dan nama pekerja sendiri. Setelah pemasangan, tim memeriksa bahwa hanya pekerja toko yang menjawab untuk aplikasi toko. Hasilnya, tugas tidak lagi hilang diam-diam.

## Mengapa perlu
Masalah antrean yang tertukar sulit terlihat. Situs tampak hidup, tetapi pekerjaan di belakang layar tidak pernah selesai. Skill ini memasang beberapa lapis pengaman sekaligus, sehingga satu kesalahan pengaturan tidak langsung merusak aplikasi lain. Skill ini juga menyediakan cara memeriksa kesehatan sistem, tidak hanya memastikan situs bisa dibuka.

## Bekerja bersama skill lain
- **stack-celery**: mengatur pekerja tugas di sisi aplikasi. Skill ini mengatur tempat antreannya.
- **ops-deploy-vps**: panduan memasang aplikasi ke server. Dipakai setelah Redis siap.
- Untuk proyek yang memakai radian-kit, ada komponen siap pakai bernama `redis-foundation`. Komponen ini bisa menggantikan penulisan pengaturan dan pemeriksaan secara manual.

## Bahan masuk dan hasil
**Yang perlu disiapkan:**
- Daftar aplikasi yang akan memakai Redis di satu server.
- Akses ke server dan kode aplikasinya.
- Redis versi 7 atau lebih baru, serta Django dan Celery.

**Yang didapat:**
- Pengaturan Redis yang terpisah untuk setiap aplikasi.
- Pengaturan pekerja tugas yang aman.
- Daftar periksa sebelum rilis dan langkah pemeriksaan setelah rilis.
- Panduan mencari penyebab tugas yang macet.

## Tips dan batasan
- Jika proyek punya aturan sendiri (misalnya di `AGENTS.md` atau `CLAUDE.md`), aturan proyek itu yang dipakai bila berbeda dengan panduan ini.
- Skill ini **tidak cocok** untuk sistem antrean lain seperti RabbitMQ atau Kafka.
- Skill ini juga tidak mencakup Redis dalam kelompok besar (Redis Cluster atau Sentinel) untuk skala besar.
