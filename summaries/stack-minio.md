---
name: stack-minio
source_hash: 40ea4748a2d8
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini membantu tim menyimpan, mengunggah, dan mengunduh file (misalnya lampiran cuti atau dokumen) dengan aman di sebuah aplikasi web. Ia juga memberi arahan memilih tempat penyimpanan file, karena MinIO, pilihan yang dulu populer, sudah tidak dipelihara lagi.

## Untuk apa
- Menjaga file tetap pribadi. Hanya orang yang berhak yang bisa membukanya.
- Memberi tautan unduh sementara. Tautan itu mati sendiri setelah sekitar 5 menit.
- Membolehkan pengguna mengunggah file langsung dari peramban (browser), dengan batas ukuran dan pemeriksaan ulang oleh server.
- Menghapus file dengan rapi, supaya tidak ada file sampah atau data tanpa file.
- Mengatur berapa lama file disimpan dan membuat salinan cadangan.
- Memandu pindah dari MinIO ke tempat penyimpanan lain.

## Dipakai di mana
Skill ini dipakai pada aplikasi web buatan sendiri yang memakai Django (kerangka pembuat aplikasi web) dan perlu menyimpan file pengguna. Contohnya aplikasi cuti, arsip dokumen, atau unggah foto. Skill ini cocok saat tim:
- menyimpan, mengunggah, atau mengunduh file;
- menyiapkan "bucket" (wadah penyimpanan file);
- memberi akses sementara ke file pribadi;
- menyebut MinIO, S3, Garage, atau SeaweedFS.

## Siapa yang memakai
Pemakai langsungnya pengembang (developer) dan petugas server (devops). Manajer dan staf mendapat manfaat tidak langsung: file mereka lebih aman dan tidak hilang.

## Contoh kasus
Sebuah kantor punya aplikasi cuti. Karyawan melampirkan surat dokter, dan lampiran itu hanya boleh dilihat atasan dan bagian SDM.

Dulu tim menaruh file di tempat yang bisa dibuka siapa saja yang tahu alamatnya. Dengan skill ini, wadah file dibuat tertutup. Saat atasan menekan "Lihat lampiran", aplikasi memeriksa dulu apakah ia berhak. Kalau berhak, aplikasi memberi tautan yang berlaku 5 menit. Nama file di penyimpanan dibuat acak oleh server, sedangkan nama asli hanya dicatat di database. Saat pengajuan cuti dihapus, filenya ikut terhapus, tetapi hanya setelah data benar-benar tersimpan.

Hasilnya, lampiran tidak bocor lewat tautan yang tersebar, dan tidak ada file yatim yang menumpuk.

## Mengapa perlu
MinIO sudah tidak dipelihara. Rilis terakhirnya Oktober 2025, dan gudang kodenya diarsipkan April 2026. Image resminya (paket instalasi siap pakai) dilaporkan tidak bisa diunduh bebas lagi sejak September 2026. Instalasi lama masih jalan, tetapi tidak menerima perbaikan keamanan lagi. Skill ini menyarankan proyek baru tidak memilih MinIO. Untuk proyek baru, ia menyebut Garage sebagai pilihan.

Skill ini juga membuat kode aplikasi tidak terikat pada satu merek penyimpanan. Kalau suatu hari harus pindah, cukup mengganti pengaturan dan menyalin file.

## Bekerja bersama skill lain
- `stack-postgresql`: mengurus cadangan database, yang salinannya bisa disimpan di tempat penyimpanan file ini.
- `stack-celery`: menjalankan tugas terjadwal, seperti pembersihan file lama.
- `stack-django`: mengatur pengaturan dasar dan susunan aplikasi.
- `ops-deploy-vps`: membantu memasang aplikasi ke server.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Kebutuhan penyimpanan file: file apa, siapa yang boleh membuka, dan berapa lama disimpan.
- Tempat penyimpanan yang dipakai sekarang atau yang akan dipakai.

**Yang didapat**
- Pengaturan penyimpanan file.
- Kode bantu untuk tautan unduh sementara dan unggah langsung.
- Layanan unggah yang aman.
- Rencana lama penyimpanan dan cadangan.
- Rencana pindah dari satu tempat penyimpanan ke yang lain.

## Tips dan batasan
- Jangan memilih MinIO untuk proyek baru. Kalau sudah memakainya, catat rencana pindahnya.
- Skill ini bukan panduan mengelola server penyimpanan skala besar. Kodenya baru diuji pada tiruan (emulator), belum pada MinIO atau Garage sungguhan.
- Fitur tiap tempat penyimpanan berbeda-beda. Garage, misalnya, tidak punya fitur menyimpan banyak versi file. Cek dulu sebelum mengandalkan suatu fitur.
- Skill ini tidak cocok untuk aplikasi yang tidak memakai Django, atau yang tidak menyimpan file sama sekali. Fakta tentang MinIO dan penggantinya juga bertanggal (per 3 Desember 2026), jadi cek ulang sebelum memutuskan.
