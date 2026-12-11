---
name: tool-figcraft
source_hash: 18faff25ebba
generated: 2026-12-10
model: "claude-sonnet-5-5"
---

## Singkatnya
Skill ini membuat AI bisa menggambar layar aplikasi (wireframe atau mockup) langsung di aplikasi desain FigCraft. AI mengubah deskripsi layar yang sudah tertulis menjadi gambar yang bisa dilihat dan dipresentasikan.

## Untuk apa
FigCraft adalah aplikasi desain di komputer. Ini aplikasi sendiri, bukan Figma. Skill ini mengajari AI cara memakainya.

AI membuat kotak, teks, dan tombol di jendela FigCraft. Lalu AI memotret hasilnya (screenshot) untuk memeriksa sendiri. Ia memperbaiki gambar sampai sesuai deskripsi.

Gambar dibuat satu per kondisi layar: kosong, sedang memuat, gagal, dan berhasil. Setiap kondisi punya bingkai sendiri. Hasilnya disimpan sebagai berkas dan bisa diekspor ke PNG atau PDF.

## Dipakai di mana
- Di FigCraft, aplikasi desain yang terpasang di komputer pemakai.
- Pada tahap desain, setelah deskripsi layar selesai ditulis dan sebelum layar dibuat menjadi program.
- Pada pekerjaan yang berhubungan dengan wireframe, mockup, atau prototipe tampilan.

## Siapa yang memakai
- Desainer, untuk menggambar layar dengan cepat.
- Pengembang (developer), untuk melihat rupa layar sebelum membuatnya.
- Pemilik produk, untuk melihat gambaran layar tanpa menunggu desainer.

## Contoh kasus
Sari adalah pemilik produk. Tim sudah punya tulisan rinci tentang layar login. Tapi pengembang dan atasan sulit membayangkannya.

Sari meminta AI menggambar layar itu di FigCraft. AI memeriksa dulu apakah FigCraft tersambung. Setelah itu AI menggambar layar login dalam empat kondisi: kosong, memuat, gagal, dan berhasil.

AI memotret hasilnya dan memperbaiki bagian yang belum pas. Gambar disimpan di folder proyek. Lokasi berkas dan nama bingkainya dicatat kembali di tulisan layar tadi.

Hasilnya, tim bisa membahas gambar nyata dalam rapat, bukan hanya teks.

## Mengapa perlu
- Gambar lebih mudah dipahami daripada teks panjang.
- AI memeriksa hasilnya sendiri lewat screenshot. Ia tidak boleh menyatakan selesai sebelum melihatnya.
- Tulisan deskripsi layar tetap menjadi acuan utama. Bila gambar dan tulisan berbeda, tulisan yang menang. Tulisan diubah dulu, lalu gambar dibuat ulang.
- AI harus jujur. Bila FigCraft tidak tersambung, AI menjelaskan cara menyambungkannya. Ia tidak boleh berpura-pura sudah menggambar.
- Gambar bisa bergaya sederhana (abu-abu) atau mengikuti gaya tampilan resmi proyek, bila diminta.

## Bekerja bersama skill lain
- **design-wireframe-spec**: menulis deskripsi layar yang menjadi bahan gambar. Skill ini wajib ada lebih dulu, kecuali hanya untuk eksplorasi cepat.
- **dev-ai-assisted-workflow**: tahap berikutnya, yaitu pengembangan dengan bantuan AI setelah desain siap.
- **stack-dasa-ui**: dibaca saat pemakai meminta gambar dengan gaya Dasa UI (design system), supaya warna dan ukurannya sesuai aturan.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Deskripsi layar yang sudah ditulis, atau penjelasan layar yang diinginkan.
- Aplikasi FigCraft terpasang dan dibuka dengan cara khusus (dengan "port kontrol"), supaya AI bisa menyambung.
- Lokasi folder proyek untuk menyimpan berkas.

**Yang didapat**
- Desain di berkas FigCraft, satu bingkai per kondisi layar.
- Ekspor gambar (PNG, SVG, atau PDF) bila diminta.
- Catatan lokasi berkas dan nama bingkai di deskripsi layar.
- Ringkasan singkat: apa yang digambar, apa yang berbeda dari deskripsi, dan pertanyaan yang masih terbuka.

## Tips dan batasan
- Simpan berkas sebelum menutup FigCraft. Simpan otomatis mati, jadi desain bisa hilang bila lupa.
- Jangan menaruh kata sandi, token, atau data pribadi asli di dalam desain. Pakai data contoh.
- Tutup FigCraft saat tidak dipakai bersama AI. Program lain di komputer yang sama bisa ikut mengaksesnya.
- Tidak cocok bila Anda memakai Figma. Skill ini hanya untuk FigCraft.
- Tidak cocok untuk desain visual final yang butuh sentuhan manusia. Hasil AI tetap perlu ditinjau orang.
