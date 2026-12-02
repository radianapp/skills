---
name: design-wireframe-spec
source_hash: feaf6149339f
generated: 2026-12-02
model: "default CLI"
---

## Singkatnya
Skill ini membantu menulis "cetak biru" sebuah layar aplikasi atau situs dalam bentuk teks, sebelum layar itu dibuat. Isinya menjelaskan apa saja yang tampil di layar dan bagaimana layar itu bereaksi.

## Untuk apa
Sebelum programmer mulai bekerja, semua orang perlu sepakat dulu tentang bentuk sebuah layar. Skill ini membuat kesepakatan itu tertulis rapi.

Hasilnya adalah dokumen teks yang mudah dibaca, dibandingkan, dan diperiksa. Ini lebih praktis daripada gambar. Gambar kasar (sketsa) atau contoh tampilan sederhana hanya dibuat bila membantu mempercepat keputusan.

Dokumen itu memuat:
- tujuan layar dalam satu kalimat;
- isi layar, diurutkan dari yang paling pertama harus dilihat pengguna;
- dari mana pengguna datang dan ke mana ia pergi sesudahnya;
- aturan pengisian data, beserta bunyi pesan kesalahannya;
- siapa yang boleh melihat dan melakukan apa;
- perubahan tampilan di layar kecil seperti ponsel;
- kemudahan bagi pengguna dengan keterbatasan, misalnya pembaca layar.

Skill ini juga mewajibkan empat keadaan layar ditulis. Keempatnya adalah:
- **Kosong**: belum ada data yang bisa ditampilkan.
- **Memuat**: layar sedang menunggu data.
- **Gagal**: terjadi masalah.
- **Berhasil**: pekerjaan selesai.

Keempat keadaan ini paling sering terlupa.

## Dipakai di mana
- Saat akan membuat layar atau alur baru yang rumit, misalnya pendaftaran awal, halaman utama berisi ringkasan, pembayaran, atau layar bertahap langkah demi langkah.
- Saat sebuah layar sering membingungkan pengguna atau punya banyak keadaan.
- Saat layar lama diubah. Dokumen yang sudah ada diperbarui, bukan dibuat ulang.
- Sebelum programmer mulai menulis kode.

## Siapa yang memakai
- Perancang tampilan (designer).
- Pemilik produk (product owner).
- Programmer (developer).

Staf non-teknis tetap bisa membaca hasilnya dan memberi masukan.

## Contoh kasus
Sari adalah pemilik produk di sebuah kantor. Timnya akan membuat layar pengajuan cuti.

Sari menyampaikan kebutuhan ini ke asisten AI yang memakai skill ini. Asisten lebih dulu mencari cerita kebutuhan pengguna (user story) dan aturan tampilan yang dipakai kantor.

Lalu asisten menulis dokumen layar. Dokumen itu mencantumkan tujuan layar, urutan isian, dan aturan setiap isian. Pesan yang tampil juga ditulis lengkap, misalnya bila sisa cuti tidak cukup atau koneksi putus. Keempat keadaan layar terisi.

Sari membaca dokumen itu bersama atasan dan programmer. Mereka menemukan satu hal yang terlewat: apa yang tampil bila atasan sedang tidak bisa menyetujui. Hal itu diperbaiki di dokumen, belum di kode.

Hasilnya, programmer membangun layar tanpa banyak menebak. Perbaikan di tahap akhir pun berkurang.

## Mengapa perlu
- Kesalahan lebih murah diperbaiki di tulisan daripada di kode.
- Pesan dan aturan yang konkret membuat programmer tidak perlu menebak.
- Setiap bagian layar terhubung ke kebutuhan pengguna. Bagian yang tidak punya kaitan mudah ketahuan, sehingga pekerjaan tidak melebar.
- Hasilnya konsisten dengan komponen dan gaya yang sudah dipakai proyek.

## Bekerja bersama skill lain
- **user-story**: lebih dulu dipakai untuk menyediakan kebutuhan pengguna yang menjadi dasar dokumen layar.
- **doc-html-render**: opsional, mengubah dokumen menjadi halaman yang rapi untuk dibaca dan dibagikan.
- **tool-figcraft**: opsional, menggambar layar di aplikasi desain berdasarkan dokumen. Dokumen tetap menjadi acuan utama.
- **architecture-dan-adr**: langkah berikutnya bila layar menuntut keputusan teknis besar.
- **development-ai-assisted**: langkah berikutnya, yaitu membuat layar dengan bantuan AI.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Nama layar atau alur yang diinginkan.
- Cerita kebutuhan pengguna (user story) yang terkait. Bila belum ada, dokumen ditandai "sementara" dan asumsinya dicatat.
- Aturan tampilan yang dipakai proyek.

**Yang didapat**
- Dokumen spesifikasi layar yang rapi.
- Versi halaman web dari dokumen itu.
- Bila perlu, sketsa kasar atau contoh tampilan sederhana per keadaan layar.
- Ringkasan serah terima: lokasi berkas, status, cerita terkait, dan pertanyaan yang masih terbuka.

## Tips dan batasan
- Satu layar sebaiknya punya satu tujuan utama. Bila ada dua tugas utama, pertimbangkan memisahnya jadi dua layar.
- Untuk layar sederhana seperti daftar, detail, atau formulir biasa, dokumen ini tidak wajib. Cukup deskripsi di cerita kebutuhan.
- Skill ini TIDAK cocok untuk desain visual final, membuat gaya tampilan baru, atau menulis kode.
- Contoh tampilan yang dihasilkan hanya gambaran awal, bukan produk jadi. Bila berbeda dengan dokumen, dokumen yang benar.
