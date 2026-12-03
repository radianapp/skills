---
name: ops-release
source_hash: d7f94bd1d5e2
generated: 2026-12-02
model: "default CLI"
---

## Singkatnya
Skill ini membantu menutup pekerjaan menjadi sebuah rilis yang rapi dan tercatat. Ia menentukan nomor versi baru, menulis catatan perubahan, dan menyiapkan penanda rilis (tag). Semua itu dilakukan tanpa menyebarkan aplikasi ke server.

## Untuk apa
Setelah fitur baru atau perbaikan selesai, hasilnya perlu "dikemas" sebelum dipakai orang banyak. Skill ini mengurus pengemasan itu.

Yang dikerjakan:
- Mengumpulkan semua perubahan sejak rilis terakhir.
- Menentukan nomor versi baru berdasarkan seberapa besar perubahannya.
- Mengganti nomor versi di semua berkas yang memuatnya.
- Menulis daftar perubahan (CHANGELOG) dan catatan rilis dengan bahasa yang mudah dipahami pengguna.
- Memperbarui dokumentasi yang ikut terpengaruh.
- Menyiapkan usulan penanda rilis (tag) di Git, yaitu cap resmi pada satu titik riwayat kerja.

## Dipakai di mana
Dipakai di akhir pekerjaan, tepat sebelum hasil kerja dirilis. Cocok saat ada permintaan seperti "naikkan versi", "update changelog", "buat release notes", atau "siapkan rilis". Skill ini berada di tahap rilis, setelah pengujian selesai dan sebelum penyebaran ke server.

## Siapa yang memakai
Pemakai utamanya pengembang, tim operasional (devops), dan agen AI pemimpin (lead agent). Manajer dan staf ikut menerima hasilnya. Catatan rilis ditulis dengan bahasa non-teknis agar mereka bisa membacanya.

## Contoh kasus
Sari adalah pengembang di sebuah tim internal. Timnya baru menyelesaikan fitur "unduh daftar cuti dalam bentuk tabel" untuk bagian SDM. Satu bug tanggal cuti yang bergeser juga sudah diperbaiki.

Sari meminta agen AI menyiapkan rilis. Agen memeriksa dulu apakah pengujian dan persetujuan pengguna (UAT) sudah selesai. Setelah itu agen menyimpulkan bahwa fitur baru yang tidak merusak apa pun berarti kenaikan tingkat menengah, misalnya dari 1.2.3 ke 1.3.0. Agen mengganti nomor versi di semua berkas, menulis daftar perubahan, dan menyusun ringkasan.

Agen lalu menunggu persetujuan Sari sebelum membuat penanda rilis. Hasilnya, rilis tercatat jelas, nomor versinya konsisten, dan tim SDM tahu apa yang baru.

## Mengapa perlu
Tanpa pencatatan, orang sulit tahu apa saja yang berubah di tiap versi. Nomor versi yang berbeda-beda antarberkas juga bisa membingungkan. Skill ini memastikan nomor versi ditentukan dengan aturan baku, catatan perubahan lengkap, dan rilis tidak jalan sebelum syarat dasarnya terpenuhi. Syarat itu mencakup pengujian lulus, tidak ada masalah keamanan serius, dan ada rencana kembali ke versi lama bila ada masalah.

Skill ini juga tidak bertindak sendiri pada langkah yang sulit ditarik kembali. Penanda rilis dan pengiriman ke repositori hanya dilakukan setelah pengguna setuju.

## Bekerja bersama skill lain
- `qa-quality-gate`: menjadi syarat awal. Skill ini memastikan pekerjaan sudah memenuhi standar selesai sebelum dirilis.
- `qa-uat-release`: menyediakan bukti bahwa pengguna sudah menguji dan menyetujui perubahan yang terlihat.
- `sec-baseline`: memeriksa bahwa tidak ada temuan keamanan serius yang masih terbuka.
- `ops-deploy-vps`: tahap berikutnya. Skill ini yang menyebarkan versi bertanda ke server dan memuat rencana kembali ke versi lama.
- `tool-rakit-release`: dipakai sebagai gerbang rilis bila proyeknya memakai RAKIT.

## Bahan masuk dan hasil
**Yang perlu disiapkan:**
- Daftar perubahan sejak rilis terakhir (riwayat kerja, permintaan perubahan, atau tiket).
- Laporan bahwa pengujian mutu dan UAT sudah lulus.
- Hasil pemeriksaan keamanan dan rencana kembali ke versi lama.
- Bila tidak ada akses ke riwayat kerja, daftar perubahan dari pengguna sendiri.

**Yang didapat:**
- Nomor versi baru yang konsisten di semua berkas.
- CHANGELOG yang diperbarui.
- Catatan rilis untuk pengguna, bila proyek memakainya.
- Usulan penanda rilis (tag).
- Ringkasan akhir berisi versi lama dan baru, berkas yang berubah, status syarat rilis, dan hal yang menunggu persetujuan.

## Tips dan batasan
- Skill ini **tidak** menyebarkan aplikasi ke server. Untuk itu pakai skill penyebaran, misalnya `ops-deploy-vps`.
- Jangan pakai skill ini bila pekerjaan belum selesai diuji. Syarat yang belum terpenuhi membuat rilis ditahan, kecuali pemilik produk memutuskan lain secara tegas.
- Skill ini tidak menebak isi rilis. Bila daftar perubahan tidak tersedia, ia akan meminta daftar itu dari pengguna.
- Bila pengguna meminta nomor versi yang tidak sesuai aturan, skill akan menunjukkan perbedaannya dan meminta konfirmasi dulu.
