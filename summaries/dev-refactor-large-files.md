---
name: dev-refactor-large-files
source_hash: 805b63104b5e
generated: 2026-11-29
model: "default CLI"
---

## Singkatnya
Skill ini membantu memecah satu file program yang terlalu besar menjadi beberapa file kecil yang tertata per fitur. Cara kerjanya tidak mengubah perilaku program, dan hasilnya dilengkapi peta yang menunjukkan fitur apa ada di file mana.

## Untuk apa
Bayangkan satu buku tebal tanpa daftar isi dan tanpa bab. Mencari satu halaman di dalamnya sangat melelahkan.

File program yang terlalu besar mirip dengan itu. Isinya campur aduk dan sulit dicari. Perubahan kecil bisa merusak bagian lain tanpa disadari.

Skill ini membagi "buku" itu menjadi bab-bab. Setiap bab membahas satu fitur atau satu alur kerja. Skill ini juga membuatkan daftar isinya.

## Dipakai di mana
- Dalam pekerjaan membuat dan merawat aplikasi, terutama saat file program sudah sangat panjang.
- Saat seseorang berkata "pecah file ini" atau "rapikan bagian yang terlalu besar".
- Sebelum menambah fitur baru ke file yang sudah gemuk.
- Dalam pembersihan menyeluruh agar semua bagian proyek punya bentuk yang sama.
- Panduan rincinya saat ini tersedia untuk aplikasi buatan Django (kerangka kerja web).

## Siapa yang memakai
Pemakai langsungnya adalah pengembang aplikasi (developer) dan perancang sistem (arsitek). Manajer dan staf tidak menjalankannya sendiri. Mereka merasakan hasilnya: perbaikan dan penambahan fitur jadi lebih cepat dan lebih aman.

## Contoh kasus
Sari adalah pengembang di tim yang mengurus aplikasi pengajuan penggantian biaya. Satu file layanan di aplikasi itu sudah sekitar seribu baris. Isinya campur: pengajuan, persetujuan, dan revisi.

Setiap kali ada fitur baru, Sari takut merusak bagian lain. Ia meminta AI memakai skill ini.

AI mencatat dulu hasil pengujian yang berlaku saat itu. Lalu AI membuat cadangan file dan menyusun rencana pemecahan. Rencana itu berupa tabel yang menunjukkan bagian mana pindah ke file mana. Sari membaca rencana dan menyetujuinya.

Setelah itu AI memindahkan kode ke tiga file: pengajuan, persetujuan, dan revisi. Cara pemanggilan dari luar tetap sama, jadi bagian lain aplikasi tidak perlu diubah. AI menjalankan pengujian lagi dan hasilnya sama dengan sebelumnya. Terakhir, AI menulis peta kode dan menyimpan perubahan dalam satu catatan khusus pemecahan.

Hasilnya, fitur baru bisa ditambahkan ke file yang tepat. Orang baru pun cepat tahu harus melihat ke mana.

## Mengapa perlu
- **Lebih aman.** Perilaku program tidak boleh berubah, dan hasil pengujian harus sama seperti sebelumnya.
- **Ada jaring pengaman.** Ada cadangan, dan rencana harus disetujui dulu sebelum file diubah.
- **Mudah dilacak.** Perubahan pemecahan dipisah dari perubahan fitur, sehingga mudah diperiksa.
- **Mudah dicari.** Peta kode menunjukkan fitur ada di file mana. Dengan peta itu, orang tidak perlu mencari dari nol.
- **Tidak jadi tempat sampah.** File dikelompokkan per fitur, bukan ditumpuk di file "serba-serbi".

## Bekerja bersama skill lain
- **doc-module:** dipakai setelah pemecahan untuk menulis dokumentasi tiap modul.
- **dev-code-patterns:** menjadi acuan agar perubahan kecil dan terpisah dari perubahan perilaku.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- File yang terlalu gemuk.
- Pengujian otomatis yang mencakup file itu. Jika belum ada, harus ditulis dulu atau pemilik menyetujui risikonya.
- Penyimpanan versi (Git), atau setidaknya salinan cadangan.
- Persetujuan pemilik terhadap rencana pemecahan.

**Yang didapat**
- File besar yang terpecah menjadi beberapa file per fitur.
- Peta kode (CODE_MAP.md) yang memetakan fitur ke file.
- Satu catatan perubahan khusus untuk pemecahan ini.
- Bukti bahwa hasil pengujian sama seperti sebelum dipecah.

## Tips dan batasan
- Skill ini hanya merapikan susunan. Kalau perlu mengubah perilaku atau menambah fitur, kerjakan terpisah.
- Tidak cocok bila file tidak punya pengujian dan pemiliknya tidak mau menanggung risikonya.
- Tidak cocok untuk file besar yang isinya satu konsep utuh dan saling bergantung erat. Dipecah paksa, hasilnya malah lebih rumit.
- Tidak perlu dipakai untuk file yang masih kecil dan rapi, kecuali sedang ada pembersihan menyeluruh agar semua bagian proyek seragam.
