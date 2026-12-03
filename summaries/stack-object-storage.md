---
name: stack-object-storage
source_hash: 94d21ea8603c
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini adalah panduan untuk menyimpan file aplikasi (dokumen, foto, backup) di "gudang file" online dengan aman, dan untuk memilih gudang yang tepat. Skill ini juga menjelaskan cara pindah dari gudang lama bernama MinIO, yang sudah tidak dirawat lagi.

## Untuk apa
Aplikasi sering perlu menyimpan file, misalnya lampiran cuti, foto kamera, atau cadangan data. Skill ini membantu tim membuat tempat penyimpanan itu aman dan rapi.

Isinya antara lain:
- File tidak dibuka untuk umum. Pengguna hanya mendapat tautan sementara yang mati dalam 5 menit.
- Nama file di gudang dibuat oleh sistem, bukan oleh pengguna. Ini mencegah nama file yang berbahaya.
- Unggah file bisa langsung dari browser, dengan batas ukuran. Setelah itu sistem memeriksa lagi file yang masuk.
- Jika data dihapus, file-nya ikut terhapus, dan tidak ada file sisa yang menumpuk.
- Ada aturan masa simpan file, misalnya backup dihapus otomatis setelah 90 hari.
- Skill ini memuat panduan backup dan pemindahan ke gudang lain.

Skill ini juga memuat catatan penting: MinIO, gudang file yang dulu populer, sudah dihentikan pengembangannya (per April 2026). Jadi proyek baru sebaiknya tidak memakainya. Skill ini menyarankan Garage sebagai pilihan untuk proyek baru.

## Dipakai di mana
- Aplikasi web buatan sendiri yang memakai Django (kerangka pembuat aplikasi web) dan perlu menyimpan atau mengunduh file.
- Saat menyiapkan atau memilih gudang file, memberi akses sementara ke file pribadi, mengatur backup dan masa simpan, atau pindah dari MinIO.
- Skill ini cocok untuk proyek yang dikelola sendiri oleh tim teknis, bukan untuk mengelola gudang file skala besar.

## Siapa yang memakai
Pemakai langsungnya adalah programmer (developer) dan petugas server (devops). Manajer atau staf bisa membaca ringkasan ini untuk memahami keputusan teknis, misalnya mengapa MinIO tidak dipilih lagi.

## Contoh kasus
Sari bekerja di bagian HR. Aplikasi cuti perusahaannya perlu menyimpan surat dokter sebagai lampiran. Timnya khawatir surat itu bisa dilihat orang yang tidak berhak.

Programmer memakai skill ini. Hasilnya:
- Surat dokter disimpan di gudang yang tertutup untuk umum.
- Saat atasan Sari ingin melihatnya, sistem memeriksa dulu apakah ia berhak. Kalau berhak, sistem memberi tautan yang hanya berlaku 5 menit.
- Nama file dibuat acak oleh sistem, sehingga nama asli surat tidak muncul di alamat file.

Tim juga menemukan bahwa gudang lama mereka adalah MinIO. Skill ini memberi urutan pindah yang aman ke gudang baru, termasuk cara memeriksa bahwa tidak ada file yang hilang.

## Mengapa perlu
- File pribadi tidak bocor lewat tautan yang terbuka atau berlaku selamanya.
- Tidak ada sampah file yang menumpuk dan memakan biaya.
- Tim tidak terjebak memakai gudang file yang sudah tidak mendapat perbaikan keamanan.
- Aplikasi ditulis tidak terikat pada satu merek gudang. Kalau suatu hari perlu pindah, cukup ganti pengaturan dan salin file.

## Bekerja bersama skill lain
- **stack-postgresql**: mengatur cadangan database. Skill ini hanya mengurus pengunggahan cadangan itu ke gudang.
- **stack-celery**: menjalankan tugas terjadwal, misalnya membersihkan file lama.
- **stack-django**: mengurus pengaturan dasar aplikasi.
- **ops-deploy-vps**: memasang aplikasi ke server.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Kebutuhan penyimpanan file: jenis file, siapa yang boleh melihat, dan berapa lama disimpan.
- Gudang file yang dipakai atau akan dipakai. Jika sudah ada, sebutkan mereknya.
- Kunci akses gudang, diisi sendiri oleh tim. Agen AI tidak boleh menuliskan kunci asli.

**Yang didapat**
- Pengaturan penyimpanan file untuk aplikasi.
- Kode untuk unggah, unduh dengan tautan sementara, dan penghapusan file.
- Rencana masa simpan file dan cadangan.
- Rencana pindah gudang, lengkap dengan alat pemeriksa selisih file.

## Tips dan batasan
- Skill ini bukan panduan mengelola server gudang file secara mendalam.
- Kodenya baru diuji di tiruan gudang (emulator), belum di MinIO atau Garage sungguhan. Uji dulu sebelum dipakai untuk data penting.
- Fakta tentang MinIO, Garage, dan SeaweedFS bertanggal 3 Desember 2026. Cek ulang sebelum mengambil keputusan.
- Skill ini tidak cocok jika aplikasi tidak memakai Django, atau jika Anda hanya butuh file yang memang untuk umum, seperti logo. File publik cukup dilayani lewat cara biasa.
- Perintah yang menyentuh server dijalankan manusia. Agen AI hanya menyiapkan perintahnya.
