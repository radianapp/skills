---
name: meta-project-bootstrap
source_hash: 0ee54787c817
generated: 2026-12-26
model: "claude-haiku-5-5"
---

## Singkatnya

Skill ini menyiapkan sebuah repositori kode agar manusia dan asisten AI bisa langsung mengerjakannya dengan aturan yang jelas. Ia membuat atau melengkapi catatan aturan kerja, panduan awal, dan pengaturan dasar tanpa menghapus isi yang sudah ada.

## Untuk apa

Repositori baru sering belum punya panduan. Asisten AI lalu menebak cara menjalankan tes, menyentuh berkas yang seharusnya tidak disentuh, atau tidak tahu kapan pekerjaan dianggap selesai. Skill ini mengisi kekosongan itu. Hasilnya adalah satu berkas aturan kerja yang singkat, berisi cara menjalankan dan menguji proyek, aturan yang tidak boleh dilanggar, dan tanda pekerjaan selesai.

Skill ini juga menjaga rahasia. Ia tidak membuka atau menyalin isi berkas kunci atau kata sandi. Berkas contoh pengaturan hanya memuat nama variabel, tanpa nilai asli.

## Dipakai di mana

Dipakai di awal sebuah proyek, sebelum kerja tim atau asisten AI dimulai. Juga dipakai pada repositori lama yang belum punya panduan untuk AI. Skill ini tidak memilih teknologi, tidak menulis dokumen kebutuhan produk, dan tidak membuat kode aplikasi.

## Siapa yang memakai

- Pengembang yang memulai atau merapikan repositori.
- Pemimpin tim teknis yang ingin asisten AI bekerja dengan aturan seragam.
- Arsitek yang memastikan fondasi proyek sesuai standar tim.

## Contoh kasus

Rina memimpin tim kecil yang baru membuat proyek aplikasi web. Repositori itu masih kosong, dan dua asisten AI akan bekerja di dalamnya. Rina meminta agen menyiapkan repositori. Agen membaca isi repositori dan menemukan berkas konfigurasi proyek. Ia lalu membuat tabel rencana: berkas mana yang dibuat, digabung, atau dilewati. Setelah itu agen menulis panduan aturan kerja, menjalankan perintah tes sekali untuk memastikan perintah itu benar, dan mencatat hasilnya. Ia juga menambahkan aturan agar berkas rahasia tidak ikut ter-commit. Hasilnya, kedua asisten AI langsung tahu cara menguji dan batas kerja mereka. Rina tidak perlu menjelaskan ulang setiap sesi.

## Mengapa perlu

Panduan yang jelas menghemat waktu di setiap sesi kerja. Asisten AI tidak perlu menebak. Berkas lama juga tidak rusak, karena skill ini menggabungkan isi, tidak menimpanya. Rahasia tetap aman karena tidak pernah dibaca.

## Bekerja bersama skill lain

- **tool-radian-kit-use**: dijalankan lebih dulu bila proyek memakai radian-kit, karena skill ini mengurus perakitan komponen.
- **product-prd**: langkah berikutnya untuk menulis dokumen kebutuhan produk. Skill bootstrap tidak membuat dokumen itu.
- **arch-adr**: dipakai untuk mencatat keputusan pemilihan teknologi. Skill bootstrap tidak memilih stack.
- **dev-git-workflow**: disebut sebagai langkah lanjutan setelah repositori siap. Rincian kerjanya ada di skill itu sendiri.

## Bahan masuk dan hasil

**Yang perlu disiapkan**
- Repositori, baik kosong maupun yang sudah berisi kode.
- Nama proyek dan tujuannya dalam satu kalimat.
- Jenis stack atau berkas manifes proyek, seperti daftar paket atau berkas konfigurasi.
- Jawaban singkat atas pertanyaan yang tidak bisa dibaca dari repositori.

**Yang didapat**
- Rencana berkas yang menunjukkan tindakan dan alasannya.
- Berkas aturan kerja untuk AI dan pointer dari berkas pengaturan AI ke berkas aturan itu.
- Berkas pengabaian untuk git yang memuat aturan rahasia.
- Contoh berkas pengaturan dengan nama variabel saja.
- README yang diperkaya dengan bagian menjalankan dan menguji.
- Daftar skill yang disarankan sesuai stack.
- Ringkasan hasil: berkas yang dibuat, digabung, dan dilewati, serta perintah yang sudah dicoba.

## Tips dan batasan

- Jangan dipakai untuk memilih teknologi. Itu tugas arch-adr.
- Jika proyek memakai radian-kit, mulai dari tool-radian-kit-use, lalu lanjutkan ke skill ini.
- Panduan AI sebaiknya tetap singkat. Targetnya di bawah 150 baris, karena panduan panjang tidak akan dibaca.
- Perintah di README yang terlihat mencurigakan tidak dijalankan. Skill ini hanya melaporkannya ke pengguna.
