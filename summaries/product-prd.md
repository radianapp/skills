---
name: product-prd
source_hash: 5fe99239409b
generated: 2026-12-02
model: "default CLI"
---

## Singkatnya
Skill ini membantu menyusun atau memperbarui dokumen kebutuhan produk (disebut PRD). Dokumen itu menjelaskan apa yang akan dibangun dan mengapa, sebelum pekerjaan desain atau teknis dimulai.

## Untuk apa
Tim sering mulai membangun sesuatu tanpa kesepakatan tertulis tentang masalah yang ingin diselesaikan. Akibatnya hasil kerja meleset dan harus diulang.

Skill ini menghasilkan satu dokumen yang menjawab tiga hal:
- **Mengapa**: masalah apa yang terjadi, siapa yang terdampak, dan buktinya.
- **Apa**: hasil yang dikejar, hal yang sengaja tidak dikerjakan, dan fitur yang harus ada.
- **Bagaimana tahu berhasil**: ukuran keberhasilan dengan angka dan batas waktu.

Skill ini tidak memutuskan cara teknisnya. Itu urusan tahap berikutnya.

## Dipakai di mana
- Saat memulai produk, proyek, atau fitur besar yang baru.
- Saat dokumen kebutuhan yang sudah ada perlu diperbarui atau dinaikkan versinya.
- Sebelum desain tampilan atau rancangan teknis dimulai.

Hasilnya disimpan sebagai berkas di folder dokumen proyek. Bila ada, dibuatkan juga versi yang enak dibaca di browser.

## Siapa yang memakai
- Product manager dan product owner.
- Business analyst.
- Agen AI lain yang meminta dokumen kebutuhan sebagai bahan kerja.

Manajer dan staf yang menyetujui dokumen juga ikut terlibat, karena status "disetujui" hanya boleh diberikan oleh manusia.

## Contoh kasus
Bu Rina memimpin tim keuangan. Sebanyak 38% tagihan pelanggan dibayar terlambat. Empat stafnya menghabiskan sekitar 6 jam seminggu untuk menelepon pelanggan.

Ia meminta dokumen kebutuhan untuk fitur pengingat jatuh tempo. Skill bertanya dulu hal yang belum jelas, misalnya siapa yang paling terdampak.

Skill lalu menulis draf berisi masalah dan buktinya, tujuan, serta ukuran keberhasilan. Hal yang belum diketahui, seperti target persentase yang diinginkan, ditandai sebagai asumsi dan masuk daftar pertanyaan terbuka.

Hasilnya, tim punya dokumen yang jelas dan Bu Rina tinggal memutuskan pertanyaan yang tersisa. Setelah itu dokumen bisa disetujui.

## Mengapa perlu
- Semua orang bekerja dari rujukan yang sama.
- Angka tidak dikarang. Angka usulan diberi tanda "asumsi" dan dibahas dulu.
- Ada daftar "yang tidak akan dikerjakan", sehingga permintaan tambahan tidak terus membengkak.
- Setiap kebutuhan punya nomor dan terkait ke tujuan, sehingga mudah dilacak dan diuji.
- Setiap perubahan tercatat dengan nomor versi.

## Bekerja bersama skill lain
- **doc-html-render**: mengubah dokumen menjadi halaman yang rapi untuk dibaca dan dibagikan. Ini opsional.
- **product-user-story**: memecah kebutuhan di dokumen menjadi cerita pemakai dan daftar pekerjaan. Dipakai sesudah dokumen ini.
- **arch-design**: menyusun rancangan teknis berdasarkan dokumen ini. Dipakai sesudah dokumen ini.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Ide produk atau fitur.
- Bukti masalah, seperti hasil wawancara, data, atau tiket keluhan.
- Siapa pemakai yang disasar.
- Batasan, seperti waktu, biaya, atau aturan.

**Yang didapat**
- Satu dokumen kebutuhan produk berstatus draf, lengkap dengan nomor versi.
- Versi yang enak dibaca di browser, bila tersedia.
- Daftar hal yang harus diputuskan sebelum dokumen bisa disetujui.
- Ringkasan serah terima untuk skill atau agen berikutnya.

## Tips dan batasan
- Siapkan bukti masalah dan angka awal. Tanpa itu, banyak bagian akan berisi pertanyaan terbuka.
- Untuk eksperimen kecil yang mungkin dibuang, minta versi ringkas (Lite).
- Skill ini tidak menyetujui dokumennya sendiri. Persetujuan harus dari manusia.
- Jangan dipakai untuk memilih teknologi, menulis cerita pemakai, atau tugas pemrograman biasa. Untuk itu ada skill lain.
