---
name: ops-deploy-vps
source_hash: 5a1ad88696ce
generated: 2026-12-02
model: "default CLI"
---

## Singkatnya
Skill ini membantu memindahkan aplikasi web buatan tim ke server sewaan (VPS) supaya bisa dipakai orang lewat internet. Skill ini memandu agar pemindahannya aman, rapi, dan bisa dibatalkan bila ada masalah.

## Untuk apa
Aplikasi yang sudah jadi masih ada di komputer pembuatnya. Agar pelanggan atau staf bisa memakainya, aplikasi harus dipasang di server yang menyala terus.

Skill ini memandu langkah-langkahnya:
- memilih cara pemasangan yang paling cocok,
- menyiapkan server baru dengan pengaman,
- menjalankan aplikasi beserta pekerjaan latarnya,
- memasang alamat web yang aman (bergembok, https),
- menyiapkan jalan mundur bila pemasangan bermasalah.

Skill ini fokus pada aplikasi yang dibuat dengan Django.

## Dipakai di mana
- Saat menyiapkan server baru untuk aplikasi.
- Saat memasang versi baru aplikasi ke server yang sudah berjalan.
- Saat menulis pengaturan server, misalnya agar aplikasi menyala otomatis atau alamat webnya aman.
- Saat bingung memilih cara pemasangan: sederhana, memakai wadah (container), atau sistem besar (Kubernetes).

## Siapa yang memakai
Pemakai langsung adalah tim teknis: pengelola server (devops) dan pengembang. Staf dan manajer tidak menjalankan skill ini sendiri. Mereka mendapat manfaat berupa aplikasi yang stabil, aman, dan bisa dipulihkan.

## Contoh kasus
Sebuah tim kecil punya aplikasi pencatatan pesanan yang sudah selesai diuji. Mereka baru menyewa server kosong dan ingin aplikasinya bisa dibuka lewat alamat web perusahaan.

Pengembang meminta bantuan AI dengan skill ini. AI menyarankan cara paling sederhana untuk satu server dan menulis pengaturan serta skrip pemasangannya. Sebelum menyerahkan, AI memeriksa semua yang bisa diperiksa tanpa server dan menyebut yang belum teruji. Setiap perintah berhak tinggi ditunjukkan dulu, dan pengembang yang menjalankannya di server.

Hasilnya, aplikasi berjalan dengan alamat bergembok. Versi sebelumnya tercatat, data dicadangkan, dan skrip mundur sudah siap. Saat versi baru bermasalah, tim kembali ke versi lama dalam hitungan menit.

## Mengapa perlu
Memasang aplikasi ke server mudah salah dan akibatnya mahal. Satu pengaturan yang terlewat bisa membuka data rahasia atau membuat aplikasi mati.

Skill ini menyediakan daftar periksa yang sama untuk setiap pemasangan. Skill ini juga menahan godaan memakai teknologi yang rumit padahal tidak dibutuhkan. Perintah berisiko selalu ditanyakan dulu kepada manusia.

## Bekerja bersama skill lain
- **stack-django**: mengatur konfigurasi aplikasi Django sebelum dipasang.
- **stack-celery**: mengatur pekerjaan latar, seperti kirim email atau laporan terjadwal.
- **stack-postgresql**: mengatur cadangan database dan cara memulihkannya.
- **sec-baseline**: memberi patokan keamanan aplikasi.
- **ops-release**: menyiapkan nomor versi dan catatan perubahan. Skill ini sendiri tidak memasang aplikasi, dan pemasangannya dikerjakan skill ops-deploy-vps.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Aplikasi Django yang sudah siap dirilis.
- Akses ke server (lewat SSH).
- Nama domain (alamat web).
- Kesediaan pemakai untuk menyetujui perintah berhak tinggi (sudo).

**Yang didapat**
- Server yang sudah diatur dengan aman.
- Aplikasi yang berjalan dan menyala otomatis.
- Skrip pemasangan dan pengaturan yang siap dipakai.
- Daftar periksa keamanan.
- Langkah mundur (rollback) bila ada masalah.

## Tips dan batasan
- Coba di server uji (staging) lebih dulu bila ada. Catat versi yang sedang berjalan dan cadangkan data sebelum memasang.
- Jangan pilih sistem besar (Kubernetes) hanya karena terdengar canggih. Untuk satu aplikasi dan tim kecil, cara sederhana biasanya sudah cukup.
- Skill ini tidak cocok untuk mengatur nama domain (DNS) atau layanan cloud. Skill ini juga bukan untuk aplikasi non-Django, dan bahasan Kubernetes di dalamnya hanya ringkas.
- AI hanya menulis pengaturan dan skrip. Perintah di server dijalankan oleh manusia, dan isi berkas rahasia (`.env`, kunci, kata sandi) tidak boleh ditampilkan di percakapan.
