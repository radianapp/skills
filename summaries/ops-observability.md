---
name: ops-observability
source_hash: 09155c371cb1
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini membantu tim merancang cara "mengintip" kesehatan sebuah aplikasi. Hasilnya: catatan kejadian (log) yang rapi dan aman, ukuran kinerja, pemeriksaan sehat, dan peringatan yang jelas tindak lanjutnya.

## Untuk apa
Aplikasi kadang mati atau lambat tanpa meninggalkan jejak. Tim lalu bingung mencari penyebabnya. Skill ini membantu tim menjawab dua pertanyaan: "Apa yang terjadi?" dan "Mengapa?", tanpa harus masuk ke server.

Skill ini mengatur beberapa hal:
- **Catatan kejadian (log)** yang tersusun rapi. Setiap catatan punya nomor penelusuran supaya satu permintaan pengguna mudah diikuti.
- **Angka kinerja (metrik)**, misalnya berapa banyak permintaan masuk, berapa yang gagal, dan seberapa cepat dilayani.
- **Pemeriksaan sehat**: dua alamat khusus untuk mengecek apakah aplikasi hidup dan siap melayani.
- **Target mutu layanan (SLO)**, misalnya 99,5% permintaan berhasil dalam 30 hari. Angkanya hanya usulan sampai ada data nyata.
- **Peringatan (alert)** yang jelas: siapa pemiliknya, apa dampaknya bagi pengguna, dan langkah pertama yang harus dilakukan.
- **Aturan keamanan**: kata sandi, token, nomor kartu, dan isi dokumen tidak boleh masuk catatan.
- **Lama penyimpanan catatan**, misalnya 14–30 hari.

Skill ini juga bisa memeriksa kode yang sudah ada. Ia mencari kebocoran data sensitif dan catatan yang berantakan, lalu memperbaikinya.

## Dipakai di mana
- Saat menambah pencatatan (logging) atau pemantauan (monitoring) pada aplikasi.
- Saat layanan sering mati tanpa jejak.
- Saat peringatan terlalu berisik dan sering diabaikan.
- Saat ada pertanyaan "bagaimana kita tahu aplikasi ini sehat?".
- Saat meninjau kode yang mencatat permintaan pengguna.

## Siapa yang memakai
Terutama tim teknis: devops, developer, dan insinyur keamanan. Manajer dan staf non-teknis bisa memakai hasilnya, misalnya target mutu dan daftar peringatan, untuk memahami seberapa andal layanan mereka.

## Contoh kasus
Sebuah tim punya aplikasi pemesanan. Beberapa kali seminggu, aplikasi berhenti dan tidak ada yang tahu sebabnya. Catatan yang ada hanya kalimat bebas. Ternyata ada juga yang menyimpan token pengguna.

Tim meminta skill ini merancang ulang pencatatan dan peringatan. Skill mendata layanan dan jalur penting pengguna. Skill menyusun catatan rapi dengan nomor penelusuran dan menghapus data rahasia dari catatan. Skill menambahkan dua pemeriksaan sehat dan mengusulkan target mutu. Skill juga menulis daftar peringatan, lengkap dengan pemilik, dampak, dan panduan langkah pertama.

Hasilnya: saat pembayaran gagal, tim bisa melacak satu pesanan dari awal sampai akhir. Peringatan yang muncul jelas siapa yang harus bertindak. Tidak ada lagi data rahasia di catatan.

## Mengapa perlu
Catatan yang membocorkan rahasia lebih berbahaya daripada tidak ada catatan sama sekali. Peringatan yang tidak jelas tindak lanjutnya membuat tim terbiasa mengabaikannya. Skill ini menjaga keduanya tetap berguna dan aman. Ukurannya juga dari sisi pengguna, bukan sekadar beban mesin.

## Bekerja bersama skill lain
- **ops-runbook**: dipakai setelah ini untuk pemulihan saat terjadi gangguan. Setiap peringatan mengarah ke panduannya.
- **sec-baseline**: dipakai setelah ini untuk memeriksa standar keamanan dasar.
- **ops-deploy-vps**: bukan pasangan langsung, tetapi menangani pemasangan server. Itu di luar tugas skill ini.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Kode atau layanan yang sedang berjalan.
- Kebutuhan keandalan, misalnya seberapa sering boleh mati.
- Pengaturan pencatatan yang sudah ada.

**Yang didapat**
- Rencana pencatatan, angka kinerja, pemeriksaan sehat, target mutu, dan peringatan.
- Perubahan pada kode pencatatan.
- Daftar peringatan lengkap dengan panduan tindakan.
- Laporan serah terima, termasuk hal yang belum terverifikasi.

## Tips dan batasan
- Skill ini belum diuji dengan agen sungguhan. Statusnya masih draf.
- Skill ini tidak memilih produk pemantauan dan tidak memasang apa pun di server. Fokusnya pada rancangan dan kode aplikasi.
- Tidak cocok untuk memulihkan layanan yang sedang gangguan. Untuk itu, pakai ops-runbook.
- Tidak cocok untuk memasang atau menyiapkan server. Untuk itu, pakai ops-deploy-vps.
