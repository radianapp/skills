---
name: stack-pytest-django
source_hash: dbba95b86927
generated: 2026-12-02
model: "default CLI"
---

## Singkatnya
Skill ini adalah panduan menulis "pengecekan otomatis" untuk aplikasi web buatan Django. Tujuannya agar setiap fitur dan perbaikan diperiksa oleh program, bukan hanya dicoba manual oleh orang.

## Untuk apa
Aplikasi yang terus berubah mudah rusak diam-diam. Fitur lama bisa mati saat fitur baru ditambahkan.

Skill ini membantu agar pengecekan otomatis ditulis dengan cara yang sama dan rapi di semua proyek. Pengecekan itu disebut "test".

Skill ini mengatur beberapa hal:
- Penyiapan lingkungan uji yang cepat, aman, dan tidak menyentuh layanan sungguhan. Misalnya email tidak benar-benar terkirim dan berkas tidak benar-benar tersimpan.
- Pola penulisan test untuk halaman, formulir, data pengguna, dan tugas latar belakang.
- Cara menjalankan test dan membaca hasilnya.

## Dipakai di mana
Skill ini dipakai di proyek aplikasi web yang dibangun dengan Django. Ia dipakai saat menambah fitur, memperbaiki kesalahan, atau menyiapkan pengaturan pengujian di proyek.

Ia juga dipakai ketika seseorang meminta "buatkan test" atau ingin tahu seberapa banyak kode yang sudah teruji.

## Siapa yang memakai
- Pengembang (programmer) yang menulis fitur.
- Penguji kualitas (QA) yang memeriksa hasil kerja.
- Asisten AI yang membantu keduanya menulis dan menjalankan test.

Manajer tidak perlu menjalankannya sendiri. Manajer cukup tahu bahwa skill ini ada dan apa manfaatnya.

## Contoh kasus
Sebuah kantor punya aplikasi pengajuan cuti. Seorang pengembang menambah halaman pengajuan cuti baru. Ia meminta asisten AI membuat pengecekan untuk halaman itu.

Asisten memakai skill ini. Ia menulis pengecekan untuk beberapa keadaan:
- Pengajuan berhasil.
- Orang yang belum masuk (login) mencoba membuka halaman.
- Seorang karyawan mencoba melihat cuti milik karyawan lain.
- Tanggal selesai lebih awal dari tanggal mulai.
- Isian dikosongkan atau terlalu panjang.

Lalu ia menjalankan semuanya. Ia hanya melaporkan hasil yang benar-benar sudah dijalankan.

Hasilnya, kesalahan yang berbahaya langsung ketahuan. Contohnya, karyawan yang bisa mengintip cuti rekannya.

## Mengapa perlu
- **Lebih aman.** Skill ini mewajibkan pengecekan akses. Pengecekan itu memastikan orang tidak bisa melihat data milik orang lain.
- **Lebih cepat.** Lingkungan uji diatur agar tidak menunggu hal-hal yang lambat.
- **Lebih jujur.** Pengecekan harus bisa gagal bila kodenya salah. Test yang selalu lulus tidak berguna.
- **Lebih dini.** Peringatan tentang fitur lama yang akan dihapus muncul sebagai kegagalan, jadi ketahuan sebelum pembaruan sistem.
- **Lebih terpercaya.** Angka cakupan bukan tujuan. Yang diutamakan adalah aturan bisnis dan alur penting.

## Bekerja bersama skill lain
- **qa-quality-gate:** Setelah test lulus, skill ini menjadi pintu pemeriksaan berikutnya. Skill itu juga menentukan angka minimal cakupan test.
- **dev-code-patterns:** Memberi pola kode agar aturan bisnis bisa dites tanpa database.
- **stack-drf:** Memuat daftar lengkap pengecekan untuk layanan data (API).
- **stack-celery:** Memuat pola menguji tugas yang berjalan di latar belakang.
- **qa-uat-release:** Dipakai untuk uji coba di browser oleh pengguna. Hal itu tidak dicakup skill ini.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Kode aplikasi Django yang akan dites.
- Database PostgreSQL untuk test yang menyentuh data.
- Aturan proyek, misalnya perintah menjalankan test dan angka minimal cakupan.

**Yang didapat**
- Berkas test yang lulus.
- Pengaturan khusus lingkungan uji.
- Konfigurasi pengujian yang ketat.
- Laporan hasil test yang benar-benar dijalankan.

## Tips dan batasan
- Jangan pakai skill ini untuk uji tampilan di browser dari awal sampai akhir. Untuk itu ada `qa-uat-release`.
- Skill ini tidak cocok untuk proyek yang bukan Django.
- Jika test belum bisa dijalankan, katakan terus terang. Jangan menyatakan "sudah lulus".
- Gunakan database yang sama jenisnya dengan produksi. Jangan arahkan test ke database produksi.
