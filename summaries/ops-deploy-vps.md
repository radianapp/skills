---
name: ops-deploy-vps
source_hash: 1b6055887b7e
generated: 2026-12-27
model: "claude-haiku-5-5"
---

## Singkatnya
Skill ini adalah panduan untuk memasang aplikasi Django di server (VPS) sampai bisa diakses publik dengan aman, dan untuk memperbarui atau mengembalikannya bila ada masalah.

## Untuk apa
Skill ini membantu tim menyiapkan server sewaan di internet, memasang aplikasi, dan menjalankannya dengan koneksi aman (HTTPS). Panduannya mencakup:
- Memilih cara pasang yang sesuai dengan kebutuhan tim.
- Menyiapkan server supaya aman dari akses yang tidak sah.
- Menjalankan aplikasi dan pekerja latar belakang (tugas yang berjalan di belakang layar, misalnya kirim email terjadwal).
- Mengatur web server (Nginx) dan sertifikat SSL (gembok HTTPS).
- Membuat skrip deploy (perintah otomatis untuk memasang versi baru) dan rollback (kembali ke versi sebelumnya).
- Memeriksa hasil setelah deploy, termasuk daftar periksa keamanan.

## Dipakai di mana
- Saat menyiapkan server baru.
- Saat memasang aplikasi pertama kali atau memasang versi baru.
- Saat menyusun pengaturan service dan web server.
- Saat memasang aplikasi lewat panel web seperti Dokploy atau Coolify.
- Saat memutuskan cara deploy yang paling cocok untuk tim.

## Siapa yang memakai
Skill ini ditujukan untuk pengembang (developer) dan orang yang mengurus server (devops). Staf non-teknis cukup tahu bahwa skill ini ada dan apa hasilnya. Mereka tidak perlu menjalankan perintahnya.

## Contoh kasus
Sebuah tim kecil punya aplikasi Django untuk mencatat persediaan. Mereka membeli server baru dan ingin aplikasi bisa dibuka lewat alamat web dengan HTTPS. Pengembang memakai skill ini untuk menyiapkan server, memasang aplikasi, dan mengatur web server serta sertifikat SSL. Setiap perintah yang butuh hak admin ditampilkan dulu dan menunggu persetujuan orang yang bertanggung jawab. Hasilnya, aplikasi berjalan dan bisa diakses. Tim juga punya cara untuk kembali ke versi sebelumnya jika ada versi baru yang bermasalah.

## Mengapa perlu
Memasang server sendiri mudah salah. Salah konfigurasi bisa membuat data bocor atau aplikasi mati. Skill ini mengumpulkan langkah yang sudah teruji dalam satu tempat. Ia juga mengingatkan hal-hal yang sering terlewat, seperti rencana kembali ke versi lama dan pengujian restore database. Dengan begitu, deploy lebih aman dan lebih mudah diulang.

## Bekerja bersama skill lain
- `stack-postgresql`: mengatur database PostgreSQL, termasuk backup dan uji restore.
- `stack-redis`: mengatur Redis, yaitu penyimpanan cepat yang dipakai aplikasi dan pekerja latar belakang.
- `stack-object-storage`: mengatur penyimpanan berkas (misalnya unggahan pengguna) di layanan yang kompatibel dengan S3.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Akses masuk ke server lewat kunci SSH (cara login yang lebih aman daripada kata sandi).
- Nama domain yang sudah diarahkan ke server.
- Aplikasi Django yang sudah siap dirilis.
- Orang yang berwenang untuk menyetujui perintah admin.

**Yang didapat**
- Server yang sudah diatur dan aman.
- Aplikasi yang berjalan dan bisa diakses lewat HTTPS.
- Catatan langkah rollback, yaitu cara kembali ke versi sebelumnya.

## Tips dan batasan
- Skill ini hanya untuk aplikasi Django di VPS. Jangan dipakai untuk aplikasi dengan teknologi lain atau untuk layanan cloud yang sudah dikelola penyedia.
- Skill ini tidak mengatur DNS (pengaturan nama domain) dan tidak mengelola akun cloud penyedia server.
- Perintah yang butuh hak admin, mengubah firewall, atau me-restart layanan produksi harus disetujui dulu.
- Untuk kebutuhan server banyak yang naik-turun otomatis, Kubernetes memang tersedia di skill ini, tetapi hanya dibahas singkat dan belum diprioritaskan.
