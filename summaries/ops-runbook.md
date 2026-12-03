---
name: ops-runbook
source_hash: 0833a01c4047
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini membantu menulis dan menjalankan "buku panduan darurat" untuk sistem komputer. Isinya langkah-langkah jelas untuk memulihkan layanan saat ada gangguan, atau untuk tugas rutin yang berisiko.

## Untuk apa
Saat layanan bermasalah, orang sering panik dan lelah. Mudah sekali salah langkah.

Skill ini memindahkan keputusan sulit ke waktu yang tenang. Langkah-langkahnya dipikirkan dan diuji lebih dulu. Saat gangguan terjadi, pelaksana tinggal mengikuti.

Satu buku panduan hanya membahas satu masalah. Misalnya:
- layanan mati dan perlu dihidupkan ulang,
- rilis baru bermasalah dan perlu ditarik kembali,
- data hilang dan perlu dipulihkan dari cadangan,
- tempat penyimpanan penuh,
- sertifikat keamanan situs kedaluwarsa,
- koneksi ke basis data (tempat data disimpan) habis.

Setiap buku panduan berisi tujuan, tanda kapan dipakai, siapa yang terdampak, syarat sebelum mulai, langkah-langkah, cara memeriksa hasil, cara membatalkan, siapa yang dihubungi, dan tanggal terakhir diuji.

## Dipakai di mana
- Saat ada gangguan layanan atau sistem yang mati.
- Saat menyiapkan prosedur sebelum gangguan terjadi.
- Saat mengerjakan tugas rutin yang berisiko, seperti memulihkan cadangan.
- Setelah sebuah sistem diluncurkan, untuk menutup celah prosedur yang belum ada.

## Siapa yang memakai
- Tim operasional sistem (DevOps).
- Pengembang aplikasi.
- Penulis dokumentasi teknis.
- Asisten AI yang diminta membantu menulis atau menjalankan prosedur ini.

Manajer dan staf non-teknis cukup tahu bahwa panduan ini ada dan bisa diminta.

## Contoh kasus
Sari adalah pengelola sistem di sebuah perusahaan. Ia khawatir: kalau data pelanggan rusak, belum ada yang tahu cara memulihkannya.

Sari meminta asisten AI membuat panduan pemulihan cadangan data. Asisten mengumpulkan fakta dari sistem yang ada. Hal yang belum diketahui ia tanyakan, tidak dikarang.

Panduan jadi. Langkah menimpa data asli ditandai "CONFIRM". Artinya, harus ada manusia berwenang yang menyetujui dulu. Sebelum itu, cadangan dipulihkan ke tempat terpisah untuk diperiksa.

Panduan lalu diuji di lingkungan percobaan dan tanggal ujinya dicatat. Beberapa bulan kemudian data memang bermasalah. Tim mengikuti panduan langkah demi langkah dan layanan pulih dengan aman.

## Mengapa perlu
- Orang yang belum pernah memegang sistem tetap bisa memulihkannya.
- Setiap langkah punya "hasil yang diharapkan", jadi pelaksana tahu langkah berhasil atau diam-diam gagal.
- Langkah berbahaya, seperti menghapus atau menimpa data, harus disetujui manusia.
- Ada cara untuk mundur bila langkah memperburuk keadaan.
- Panduan yang belum diuji hanyalah dugaan. Skill ini mewajibkan tanggal uji dicatat.

## Bekerja bersama skill lain
- **ops-deploy-vps**: sumber rincian lingkungan server, dan tempat melanjutkan setelah panduan selesai.
- **ops-release**: urusan rilis dan versi. Skill ini tidak dipakai untuk itu, tetapi bisa menjadi langkah lanjutan.
- **doc-html-render**: mengubah panduan menjadi halaman yang rapi untuk dibagikan ke tim.
- **stack-postgresql**: sumber rincian basis data saat menulis panduan pemulihan data.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Masalah atau skenario yang perlu prosedur.
- Gambaran sistem dan akses yang ada.
- Bila sedang gangguan: gejala, waktu kejadian, dan dampaknya.

**Yang didapat**
- Buku panduan tertulis dengan susunan baku, yang sudah diperiksa alat pemeriksa otomatis.
- Saat gangguan: catatan urutan kejadian dan hasil tiap langkah.
- Ringkasan akhir: berkas, skenario, status pemeriksaan, tanggal uji, dan jumlah langkah berbahaya.

## Tips dan batasan
- Panduan hanya sebaik uji terakhirnya. Uji dulu di lingkungan percobaan.
- Skill ini tidak menggantikan rencana pemulihan bencana atau aturan jaga (on-call) organisasi.
- Skill masih berstatus draf. Belum diuji bersama asisten AI sungguhan.
- Tidak cocok untuk memasang aplikasi pertama kali (pakai ops-deploy-vps) atau mengatur rilis versi (pakai ops-release).
