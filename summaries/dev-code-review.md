---
name: dev-code-review
source_hash: 8489e4631a5d
generated: 2026-12-12
model: "default CLI"
---

## Singkatnya
Skill ini memeriksa perubahan kode program secara terstruktur sebelum digabungkan ke sistem utama. Tujuannya agar masalah mahal seperti celah keamanan, kehilangan data, atau kerusakan sistem bisa tertangkap lebih awal.

## Untuk apa
Skill ini dipakai untuk menilai apakah perubahan kode sudah aman, benar, dan siap digabungkan. Pemeriksaan mencakup ketepatan logika, keamanan data, ketahanan saat terjadi gangguan, kelengkapan tes, kecepatan kerja sistem, serta kerapian kode.

## Dipakai di mana
Skill ini dipakai pada tahap pembangunan aplikasi, tepat sebelum perubahan kode digabungkan ke cabang utama. Cocok digunakan saat memeriksa hasil kerja sendiri, memeriksa kiriman kode dari rekan tim, maupun memeriksa kode yang dibuat oleh agen AI.

## Siapa yang memakai
Skill ini ditujukan bagi pengembang aplikasi, perancang sistem, penguji kualitas (QA), dan pemeriksa keamanan. Manajer atau pemilik proyek juga bisa membaca laporan hasilnya untuk memahami risiko sebelum memberi izin penggabungan kode.

## Contoh kasus
Seorang pengembang baru saja menyelesaikan fitur baru dan hendak menggabungkannya ke sistem utama. Sebelum digabungkan, ia meminta pemeriksaan dengan skill ini. Pemeriksa menemukan bahwa ada celah keamanan pada cara kode membaca data pengguna, dan ada perubahan basis data (tempat penyimpanan data) yang berisiko mengunci sistem. Karena temuan ini masuk kategori wajib diperbaiki, penggabungan ditunda sampai pengembang memperbaikinya. Sistem utama pun selamat dari gangguan.

## Mengapa perlu
Pemeriksaan yang asal-asalan sering hanya membahas selera penulisan, tetapi melewatkan celah keamanan atau bug yang mahal diperbaiki nanti. Dengan panduan ini, setiap temuan harus disertai lokasi persis, alasan, dan saran perbaikan, sehingga keputusan akhir manusia menjadi jelas dan terukur.

## Bekerja bersama skill lain
- **dev-git-workflow**: Mengatur proses penggabungan dan penyimpanan versi kode setelah pemeriksaan selesai.
- **qa-quality-gate**: Memastikan standar mutu terpenuhi sebelum fitur dinyatakan siap rilis.
- **sec-baseline**: Menjadi rujukan pemeriksaan keamanan dasar secara menyeluruh.
- **sec-threat-model**: Dipakai saat perubahan menyentuh fitur sensitif untuk memetakan ancaman keamanan lebih dalam.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Daftar perubahan kode atau berkas yang ingin diperiksa.
- Penjelasan singkat tentang maksud dari perubahan tersebut.

**Yang didapat**
- Laporan pemeriksaan berisi daftar temuan yang diurutkan dari yang paling kritis hingga saran ringan, lengkap dengan lokasi, dampak, dan saran perbaikan.
- Keputusan akhir: setuju digabungkan, setuju dengan catatan, atau minta perubahan terlebih dahulu.

## Tips dan batasan
- Skill ini hanya menghasilkan laporan dan tidak mengubah kode secara otomatis, kecuali diminta.
- Tidak cocok dipakai untuk memperbaiki bug yang sudah terjadi (gunakan skill debugging) atau untuk audit keamanan penuh (gunakan skill keamanan khusus).
- Skill ini tidak menggantikan keputusan manusia untuk urusan desain besar, dan tidak menjalankan uji beban atau uji peretasan langsung.
