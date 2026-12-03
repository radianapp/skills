---
name: stack-celery
source_hash: c606284ba13b
generated: 2026-12-02
model: "default CLI"
---

## Singkatnya
Skill ini berisi panduan agar pekerjaan berat di aplikasi web tidak membuat halaman lambat. Pekerjaan itu dipindah ke "jalur belakang" dan dikerjakan pelan-pelan oleh petugas khusus. Hasilnya, pengguna tetap bisa memakai aplikasi sambil menunggu.

## Untuk apa
Beberapa pekerjaan di aplikasi memakan waktu lama. Contohnya membuat laporan Excel, memproses data dengan AI, mengirim notifikasi, atau mengambil data dari situs lain. Kalau dikerjakan langsung, layar pengguna macet menunggu.

Skill ini memandu pembuat aplikasi memindahkan pekerjaan tersebut ke latar belakang (di balik layar). Alat yang dipakai bernama Celery. Skill ini juga mengatur agar pekerjaan di belakang layar:

- tidak dikerjakan dua kali dengan hasil ganda,
- diulang otomatis bila gagal karena gangguan sementara,
- tidak berjalan terlalu lama tanpa batas,
- bisa dijadwalkan, misalnya tiap malam jam 2,
- bisa dipantau, sehingga ketahuan kalau ada yang macet.

## Dipakai di mana
Dipakai saat membangun atau memeriksa aplikasi web berbasis Django (kerangka untuk membuat aplikasi web). Skill ini dipakai ketika ada:

- proses berat yang perlu dipindah dari layar utama (ekspor, AI, webhook, pengambilan data otomatis),
- tugas terjadwal, seperti membersihkan data lama,
- antrean pekerjaan dan petugas yang mengerjakannya,
- penerapan di server, termasuk memakai Docker Compose.

## Siapa yang memakai
Pemakai langsungnya adalah pengembang aplikasi dan tim yang mengurus server. Staf dan manajer tidak memakainya sendiri. Mereka merasakan hasilnya: aplikasi lebih lancar dan laporan tidak gagal di tengah jalan.

## Contoh kasus
Bu Rina, staf keuangan, menekan tombol "Unduh laporan bulanan". Dulu layarnya berputar lama, lalu sering muncul pesan gagal.

Tim pengembang memakai skill ini. Pembuatan laporan dipindah ke belakang layar. Saat Bu Rina menekan tombol, aplikasi langsung menjawab: "Laporan sedang dibuat". Statusnya tercatat di database (tempat penyimpanan data) dan tampil di layar miliknya saja. Kalau server laporan sedang gangguan sebentar, pekerjaan diulang otomatis dengan jeda yang makin panjang. Bila laporan sudah jadi, Bu Rina bisa mengunduhnya. Dia tidak perlu menunggu di depan layar.

## Mengapa perlu
Tanpa aturan yang jelas, pekerjaan di belakang layar mudah bermasalah. Pekerjaan bisa jalan dua kali, menumpuk diam-diam di antrean yang tidak punya petugas, atau berjalan tanpa batas waktu.

Skill ini memuat daftar periksa sebelum sebuah pekerjaan baru dirilis. Isinya memastikan hal-hal tadi sudah dijaga. Skill ini juga memuat daftar kesalahan umum yang perlu dihindari saat memeriksa kode.

## Bekerja bersama skill lain
- **stack-django:** menjadi dasar aplikasi Django yang pekerjaannya dipindah ke belakang layar, dan memuat panduan Docker.
- **stack-postgresql:** membahas pencadangan dan pengelolaan data terjadwal yang bisa dijalankan lewat skill ini.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Kode aplikasi Django yang sudah ada.
- Kebutuhan pekerjaan yang ingin dipindah ke belakang layar.

**Yang didapat**
- Pekerjaan latar belakang (task) yang aman dan rapi.
- Pengaturan antrean, petugas, dan jadwal otomatis.
- Pengujian (test) untuk memastikan semuanya berjalan.

## Tips dan batasan
- Jalankan daftar periksa di skill ini sebelum merilis pekerjaan latar belakang baru.
- Aturan di proyek Anda (misalnya berkas `AGENTS.md`) didahulukan bila berbeda dengan skill ini.
- Tidak cocok untuk merancang antrean pekerjaan antar-sistem yang tidak memakai Celery.
- Alat pengatur jadwal tambahan (`django-celery-beat`) sengaja tidak dipakai karena belum cocok dengan Django versi terbaru, jadi jadwal diatur lewat kode oleh pengembang. Pengubahan jadwal oleh non-pengembang belum disediakan.
