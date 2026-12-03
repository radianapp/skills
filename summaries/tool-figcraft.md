---
name: tool-figcraft
source_hash: afebdcdfa734
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini membuat AI bisa menggambar rancangan tampilan layar (wireframe atau mockup) langsung di aplikasi desain FigCraft. AI mengerjakannya berdasarkan spesifikasi layar yang sudah ditulis.

## Untuk apa
- Mengubah tulisan "layar ini isinya apa saja" menjadi gambar rancangan yang bisa dilihat.
- Membuat satu gambar untuk setiap kondisi layar: kosong, sedang memuat, gagal, dan berhasil.
- Memeriksa hasilnya dengan melihat tangkapan layar, lalu memperbaikinya sampai sesuai spesifikasi.
- Menyimpan hasilnya sebagai berkas, mengekspornya jadi gambar atau PDF, dan mencatat lokasinya di spesifikasi.
- Merevisi gambar berdasarkan komentar di dokumen desain.

## Dipakai di mana
- Di aplikasi FigCraft di komputer pemakai. FigCraft adalah aplikasi desain tersendiri, **bukan Figma**.
- Aplikasi harus dibuka dengan cara khusus (lewat "port kontrol", yaitu pintu kecil agar AI bisa menyambung).
- Dipakai pada tahap perancangan tampilan, sebelum layar dibuat menjadi program.

## Siapa yang memakai
Desainer, developer, dan pemilik produk.

## Contoh kasus
Sinta, pemilik produk, sudah menulis spesifikasi layar login. Ia ingin tim cepat melihat gambarnya.

Ia meminta AI menggambar layar itu di FigCraft. AI lebih dulu memastikan FigCraft tersambung. AI lalu membuat empat gambar: login kosong, sedang memuat, gagal masuk, dan berhasil. Tiap gambar diberi nama jelas dan disusun berdampingan.

AI melihat tangkapan layar, memperbaiki jarak yang berantakan, lalu menyimpan berkas ke folder proyek. Lokasi berkas dicatat di spesifikasi.

Hasilnya, Sinta bisa menunjukkan gambar itu ke tim tanpa menunggu desainer. Spesifikasi tetap menjadi acuan utama.

## Mengapa perlu
- Gambar lebih mudah dipahami daripada teks panjang.
- AI tidak menebak. Ia mengikuti spesifikasi, dan jika gambar berbeda dari spesifikasi, spesifikasi yang menang.
- Hasilnya diperiksa lewat tangkapan layar sebelum dinyatakan selesai.
- Jika FigCraft tidak tersambung, AI berkata terus terang dan menjelaskan cara menyambungkannya. Ia tidak pura-pura sudah menggambar.
- Ada pengaman: AI bertanya dulu sebelum menghapus halaman atau menimpa berkas, dan tidak menaruh data rahasia di dalam desain.

Gaya gambar biasanya abu-abu sederhana. Bila diminta "sesuai tampilan produk", AI memakai warna, huruf, dan aturan dari design system proyek (kumpulan aturan tampilan yang seragam). Jika design system-nya tidak jelas, AI bertanya dan tidak menebak.

## Bekerja bersama skill lain
- **design-wireframe-spec**: menulis spesifikasi layar yang menjadi bahan gambar. Skill ini wajib ada lebih dulu.
- **stack-dasa-ui** (dan skill design system lain): menyediakan warna dan aturan tampilan bila gambar harus sesuai merek proyek.
- **dev-ai-assisted-workflow**: tahap berikutnya, yaitu membuat layar itu menjadi program bersama AI.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Spesifikasi layar, atau deskripsi layar yang jelas.
- Aplikasi FigCraft terpasang dan dibuka dengan port kontrol.
- Sambungan AI ke FigCraft sudah aktif.
- Lokasi folder untuk menyimpan berkas.

**Yang didapat**
- Gambar rancangan di berkas FigCraft, satu per kondisi layar.
- Ekspor gambar (PNG, SVG, PDF) bila diminta.
- Catatan lokasi berkas dan nama gambar di spesifikasi.
- Ringkasan: apa yang digambar, apa yang berbeda dari spesifikasi, dan pertanyaan yang masih terbuka.

## Tips dan batasan
- **Tidak cocok** bila Anda memakai Figma, plugin Figma, atau tautan figma.com. Skill ini hanya untuk FigCraft.
- **Tidak cocok** untuk desain visual akhir atau membuat design system baru. Hasilnya wireframe atau mockup turunan dari spesifikasi.
- Berkas tidak tersimpan otomatis. Minta AI menyimpannya, lalu tutup FigCraft bila tidak sedang dipakai bersama AI.
- Hasil gambar tetap perlu dilihat dan dinilai oleh manusia.
