---
name: stack-celery
source_hash: e841b80f7f3f
generated: 2026-12-27
model: "claude-haiku-5-5"
---

## Singkatnya
Skill ini membantu tim membuat pekerjaan berat berjalan di belakang layar, supaya aplikasi tetap cepat dan pekerjaan tidak hilang saat ada gangguan. Alat utamanya adalah Celery, dengan Redis sebagai tempat antrian pekerjaan.

## Untuk apa
Ada pekerjaan yang lama, seperti membuat laporan besar, memproses data dengan AI, atau mengambil data dari layanan lain. Jika dikerjakan saat pengguna menunggu di layar, halaman bisa macet atau gagal. Skill ini memindahkan pekerjaan tersebut ke antrian. Pengguna tetap bisa memakai aplikasi, sementara pekerjaan selesai di belakang layar.

Skill ini juga mengatur beberapa hal penting:
- Pekerjaan tidak dikerjakan dua kali, walaupun dipicu dua kali.
- Pekerjaan yang gagal karena gangguan sementara akan dicoba lagi, dengan jeda yang makin lama.
- Pekerjaan yang gagal karena kesalahan biasa tidak diulang terus-menerus.
- Pekerjaan yang berjalan terlalu lama dihentikan.
- Pekerjaan berjadwal, misalnya setiap malam, bisa diatur.

## Dipakai di mana
Skill ini dipakai saat tim membuat, mengubah, atau memeriksa kode yang berjalan di belakang layar. Contohnya ekspor laporan, pengiriman webhook, pemrosesan AI, pengambilan data dari situs lain, dan tugas terjadwal. Skill ini juga dipakai saat menyiapkan tempat menjalankan pekerja di server, dengan Docker Compose atau systemd.

## Siapa yang memakai
- **Developer**: menulis dan memeriksa kode pekerjaan latar belakang.
- **DevOps**: menyiapkan server, pekerja, jadwal, dan pemantauan.

## Contoh kasus
Sebuah tim keuangan sering meminta laporan Excel yang besar. Saat ini, halaman laporan sering berputar lama, lalu gagal karena waktu habis.

Setelah memakai skill ini, pengguna menekan tombol "Buat laporan". Halaman langsung menampilkan status "sedang diproses". Di belakang layar, pekerja membuat laporan. Jika server sedang sibuk dan pekerjaan gagal sementara, sistem mencoba lagi dengan jeda yang makin lama. Saat laporan siap, status berubah dan pengguna bisa mengunduhnya.

Hasilnya, halaman tidak lagi macet, dan laporan tidak hilang hanya karena koneksi putus.

## Mengapa perlu
Pekerjaan di belakang layar mudah menimbulkan masalah jika tidak diatur. Tanpa aturan, pekerjaan bisa terduplikasi, data bisa rusak, atau pekerjaan hilang saat server dimulai ulang. Skill ini memberi aturan yang sudah teruji untuk mencegah masalah tersebut. Status pekerjaan disimpan di database, sehingga pengguna selalu bisa melihat kondisi terakhirnya.

## Bekerja bersama skill lain
- **stack-django**: menyediakan dasar aplikasi tempat pekerjaan ini dipasang, termasuk lapisan layanan dan konfigurasi Docker.
- **stack-redis**: mengatur Redis sebagai antrian, termasuk pemisahan antar-aplikasi dan pemeriksaan kesehatan.
- **stack-postgresql**: mengatur pekerjaan terjadwal di database, misalnya cadangan dan pemeliharaan tabel.

## Bahan masuk dan hasil
**Yang perlu disiapkan:**
- Aplikasi Django yang sudah berjalan.
- Server Redis untuk antrian.
- Daftar pekerjaan yang berat atau lama, serta daftar pekerjaan yang perlu dijadwalkan.
- Tempat menjalankan pekerja, misalnya server dengan Docker Compose atau systemd.

**Yang didapat:**
- Kode pekerjaan latar belakang yang aman untuk dicoba ulang.
- Pengaturan antrian dan pekerja untuk setiap jenis pekerjaan.
- Jadwal pekerjaan berulang.
- Tes untuk memastikan pekerjaan berjalan sesuai rencana.

## Tips dan batasan
- **Tidak cocok untuk antrian antar-sistem yang tidak memakai Celery.** Skill ini hanya membahas Celery.
- **Pantau pekerja secara rutin.** Pekerjaan yang masuk ke antrian tanpa pekerja akan menumpuk tanpa pemberitahuan.
- **Jalankan satu penjadwal saja.** Jika ada lebih dari satu, pekerjaan terjadwal bisa berjalan dobel.
- **Beberapa alat pendukung belum cocok dengan versi Django terbaru.** Karena itu, skill ini tidak memakai django-celery-beat untuk jadwal. Jadwal memakai fitur bawaan Celery.
