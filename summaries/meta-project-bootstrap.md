---
name: meta-project-bootstrap
source_hash: 487fa7d1db5b
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini menyiapkan sebuah proyek (folder kerja) yang baru atau belum rapi. Setelah itu, orang dan asisten AI bisa langsung bekerja dengan aturan yang jelas.

## Untuk apa
Asisten AI sering bingung di awal. Ia tidak tahu cara menjalankan pengujian. Ia tidak tahu bagian mana yang tidak boleh disentuh. Ia juga tidak tahu kapan pekerjaan dianggap selesai.

Skill ini menyelesaikan masalah itu. Ia menyiapkan "fondasi" proyek:

- Sebuah berkas aturan kerja untuk AI. Isinya cara menjalankan dan menguji, kebiasaan tim, area terlarang, dan tanda pekerjaan selesai.
- Sebuah berkas kecil yang menunjuk ke berkas aturan itu, supaya aturan hanya ada di satu tempat.
- Daftar berkas yang tidak boleh ikut tersimpan atau dibagikan.
- Contoh daftar pengaturan rahasia, hanya nama dan isi palsu.
- Penjelasan proyek (README) dan indeks dokumen.
- Saran skill apa saja yang cocok dipasang untuk proyek itu.

## Dipakai di mana
- Saat memulai proyek baru.
- Saat proyek lama belum punya aturan kerja untuk AI.
- Saat Anda berkata, misalnya, "siapkan repo ini untuk kerja bareng AI", "setup proyek", atau "bootstrap".

## Siapa yang memakai
- Pengembang (programmer) yang membuka proyek baru.
- Arsitek, yaitu orang yang merancang susunan sistem.
- Agen pemimpin, yaitu AI yang mengatur AI lain.

Staf dan manajer tidak menjalankannya langsung. Namun mereka menikmati hasilnya: proyek lebih tertib dan pekerjaan AI lebih bisa diandalkan.

## Contoh kasus
Dina adalah pengembang di sebuah tim kecil. Ia baru membuat proyek aplikasi web. Folder proyeknya masih berantakan dan belum ada aturan untuk AI.

Ia meminta, "Siapkan repo ini supaya AI bisa langsung bekerja."

Skill membaca isi folder lebih dulu. Dari berkas yang ada, skill menyimpulkan bahasa pemrograman dan cara menguji. Lalu skill membuat tabel rencana: berkas mana yang dibuat, digabung, atau dilewati. Dina melihat rencana itu sebelum berkas lama diubah.

Aturan lama milik tim tetap utuh. Skill hanya menambahkan bagian yang kurang. Berkas rahasia tidak dibuka sama sekali.

Hasilnya, AI di proyek itu tahu cara menjalankan pengujian, tahu area terlarang, dan tahu kapan tugas selesai. Dina juga mendapat laporan ringkas tentang apa yang dibuat, digabung, dan dilewati.

## Mengapa perlu
- **Hemat waktu.** AI tidak perlu menebak-nebak di setiap sesi kerja.
- **Aman.** Isi berkas rahasia tidak pernah dibaca atau disalin.
- **Tidak merusak.** Aturan lama digabung, tidak ditimpa.
- **Tidak mudah dikelabui.** Jika sebuah berkas berisi perintah mencurigakan, skill tidak menjalankannya. Ia melaporkannya kepada Anda.
- **Ringkas.** Berkas aturan dibuat pendek, supaya benar-benar dibaca.

## Bekerja bersama skill lain
- **product-prd:** dipakai sesudahnya untuk menulis dokumen kebutuhan produk.
- **arch-adr:** dipakai untuk memilih teknologi dan mencatat keputusannya. Skill ini tidak ikut memilihnya.
- **dev-git-workflow:** dipakai sesudahnya untuk mengatur cara menyimpan dan mengelola perubahan kode.
- **Katalog skill repo ini:** menjadi sumber saat skill memilihkan skill yang cocok untuk proyek.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Folder proyek, kosong atau sudah berisi.
- Jenis proyek dan teknologi yang dipakai. Jika tidak ada petunjuk di folder, skill akan bertanya.

**Yang didapat**
- Rencana berkas: mana yang dibuat, digabung, atau dilewati.
- Berkas aturan kerja AI beserta berkas penunjuknya.
- Daftar berkas yang dikecualikan, contoh pengaturan rahasia, dan penjelasan proyek.
- Daftar skill yang disarankan.
- Laporan akhir: apa yang dibuat, digabung, dilewati, dan perintah mana yang sudah dicoba.

## Tips dan batasan
- Skill ini belum diuji dengan asisten AI sungguhan. Statusnya masih draf (rancangan awal).
- Skill ini tidak memilih teknologi dan tidak menulis program aplikasi. Ia hanya menyiapkan fondasi.
- Skill ini tidak cocok jika Anda ingin menulis dokumen kebutuhan produk (pakai product-prd) atau memilih teknologi (pakai arch-adr).
- Jika berkas aturan sudah lengkap dan rapi, skill ini tidak banyak menambah nilai.
