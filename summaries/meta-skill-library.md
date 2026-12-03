---
name: meta-skill-library
source_hash: 385da2cddbe7
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini membantu asisten AI mengelola "perpustakaan skill" milik Anda dengan benar. Ia mencari, membuat, memperbaiki, mengganti, dan memasang ulang skill lewat jalur resmi, supaya perubahan tidak hilang atau merusak yang sudah ada.

## Untuk apa
Skill adalah kumpulan petunjuk kerja yang diberikan ke asisten AI. Anda bisa membayangkannya seperti buku panduan kerja.

Buku-buku itu disimpan di satu tempat induk. Asisten AI memakai salinannya.

Masalahnya, asisten kadang mengubah salinan, bukan buku induknya. Saat salinan diperbarui, perubahan itu hilang.

Skill ini mencegah hal itu. Ia memastikan semua perubahan masuk ke buku induk lewat alat resmi.

Skill ini juga membantu untuk:
- mencari skill yang cocok,
- melihat daftar skill yang dimiliki,
- membuat skill baru,
- menambah atau memperbaiki aturan di skill lama,
- mengganti atau menghentikan skill yang sudah usang,
- memeriksa keamanan,
- memasang ulang skill ke asisten AI.

## Dipakai di mana
Dipakai di proyek apa pun, termasuk saat Anda sedang bekerja di proyek lain. Cukup minta asisten AI mengurus skill Anda, dan ia tahu cara menemukan perpustakaan induknya.

## Siapa yang memakai
Pemakai utamanya pengembang, agen utama, arsitek, dan manajer produk. Staf non-teknis tetap bisa meminta lewat kalimat biasa, misalnya "tambahkan aturan ini ke skill kita".

## Contoh kasus
Dina adalah manajer produk. Ia ingin semua tombol berbentuk ikon di tampilan aplikasi diberi label bacaan, supaya mudah dipakai penyandang disabilitas. Aturan itu perlu masuk ke skill desain tampilan yang sudah ada.

Ia meminta asisten AI menambahkannya. Asisten lebih dulu mencari lokasi perpustakaan induk. Ia membuka skill yang benar, menambah aturan sekecil mungkin, lalu menaikkan nomor versinya. Setelah itu ia menjalankan pemeriksaan otomatis dan melaporkan hasilnya ke Dina.

Asisten tidak langsung memasang ulang skill. Ia lebih dulu menanyakan persetujuan Dina. Setelah Dina setuju, skill baru dipasang dan aturan tadi berlaku di semua asisten.

## Mengapa perlu
- Perubahan tidak hilang. Semua tersimpan di satu sumber yang benar.
- Tidak ada kejutan. Hal yang mengubah atau menghapus selalu diperlihatkan rencananya dulu, lalu menunggu izin Anda.
- Aman dari kesalahan. Skill tidak dihapus permanen. Skill yang dipensiunkan masih bisa dikembalikan.
- Skill buatan pihak luar tidak disentuh. Asisten menawarkan salinan sendiri, bukan mengubah aslinya.
- Biaya terlihat jelas. Pengujian dan pembuatan ringkasan memakai layanan berbayar, jadi hanya dijalankan bila Anda memintanya.

## Bekerja bersama skill lain
- **agent-ask-human**: dipakai untuk meminta persetujuan Anda sebelum langkah yang mengubah atau menghapus sesuatu.
- Selain itu, skill ini bergantung pada perpustakaan skill Anda yang punya alat resmi (berbasis Python) untuk mengelola skill.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Permintaan Anda tentang skill, misalnya membuat, memperbaiki, mencari, atau mengganti.
- Perpustakaan skill induk yang bisa ditemukan di komputer. Biasanya lewat pengaturan lokasi bernama `SKILLS_HOME`.

**Yang didapat**
- Perubahan yang rapi di perpustakaan induk.
- Laporan hasil pemeriksaan.
- Rencana percobaan (tanpa mengubah apa pun) sebelum tindakan sungguhan.
- Laporan perbedaan antara skill induk dan salinan yang terpasang.
- Skill yang terpasang ulang, setelah Anda setuju.

## Tips dan batasan
- Selalu cek rencana percobaan sebelum menyetujui. Perhatikan baris yang menandakan penghapusan salinan lama.
- Bila ada salinan terpasang yang pernah diedit tangan, pindahkan dulu perubahan yang benar ke sumber. Kalau tidak, perubahan itu hilang saat pemasangan ulang.
- Skill ini tidak cocok untuk menghapus skill secara permanen, mengubah skill pihak ketiga, atau mengatur pengaturan asisten AI di luar urusan skill.
- Alat bantunya baru diuji di Linux. Belum diuji pada perpustakaan bertingkat (induk dan tambahan) yang sungguhan, jadi pantau hasilnya dengan teliti.
