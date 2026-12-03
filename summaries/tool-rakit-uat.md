---
name: tool-rakit-uat
source_hash: 858dea88cbe5
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini membantu menyusun rencana uji penerimaan (UAT, yaitu pengujian oleh pemakai untuk memastikan fitur sudah sesuai kebutuhan) untuk fitur di RAKIT. Skill ini juga menyiapkan uji otomatis yang berjalan seperti pengguna sungguhan, lengkap dengan rekaman sebagai bukti.

## Untuk apa
Sebelum fitur dinyatakan layak, harus ada bukti bahwa fitur itu bekerja seperti yang dijanjikan. Skill ini membuat bukti tersebut.

Caranya begini:
- Setiap syarat penerimaan (janji tentang apa yang harus bisa dilakukan fitur) diubah menjadi skenario uji.
- Tiap skenario berisi langkah, data uji, hasil yang diharapkan, dan kolom lulus atau gagal.
- Skenario "gagal" juga dibuat. Contohnya: apa yang terjadi jika pengguna salah mengisi, atau tidak punya izin.
- Skenario yang bisa dijalankan komputer dibuat menjadi uji otomatis.
- Hasil uji disimpan sebagai rekaman video dan tangkapan layar asli.

## Dipakai di mana
Skill ini dipakai pada proyek yang memakai RAKIT. Waktunya setelah tahap G2, yaitu ketika fitur sudah selesai dibuat dan siap diuji.

Pemakai bisa mengetik `/rakit-uat`. Bisa juga meminta "rencana UAT", "skenario uji penerimaan", atau "flow E2E" (uji otomatis dari awal sampai akhir sebuah alur kerja).

## Siapa yang memakai
- Penguji (QA)
- Developer
- Pemilik produk

## Contoh kasus
Sari adalah pemilik produk. Tim sedang menyelesaikan fitur pengajuan cuti. Ia perlu yakin fitur itu benar sebelum dipakai karyawan.

Ia meminta skill ini menyusun rencana UAT cuti. Skill membaca cerita pengguna dan syarat penerimaannya. Lalu skill membuat dokumen berisi tabel skenario. Contohnya "karyawan mengajukan cuti" dan "karyawan yang tidak berhak mencoba menyetujui cuti". Data ujinya data rekaan, bukan data karyawan asli.

Skill juga membuat uji otomatis dan menjalankannya bila alat pendukung tersedia. Hasilnya berupa rekaman layar dan tangkapan layar asli.

Di akhir, skill melapor jujur: berapa skenario yang sudah otomatis, berapa yang masih harus diuji orang, dan apakah hasilnya lulus atau gagal. Sari lalu memakai dokumen dan bukti itu untuk memutuskan.

## Mengapa perlu
- Setiap janji fitur punya pengujian, jadi tidak ada yang terlewat.
- Bukti berupa rekaman asli, bukan gambar buatan. Hasilnya bisa dipercaya.
- Data pribadi asli tidak dipakai, jadi lebih aman.
- Hasil yang gagal tetap dilaporkan apa adanya.
- Dokumen punya kolom tanda tangan penguji, sehingga ada pihak yang bertanggung jawab.

## Bekerja bersama skill lain
- `tool-rakit`: skill dasar RAKIT yang harus ada lebih dulu, dan aturan keamanannya berlaku di sini.
- `qa-uat-release`: dipakai sebagai acuan bila proyek memakai format UAT umum.
- `doc-html-render`: mengubah dokumen UAT menjadi halaman yang rapi dan mudah dibaca.
- `tool-rakit-release`: langkah berikutnya, yaitu rilis setelah pengujian selesai.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Cerita pengguna (user story) beserta syarat penerimaannya, atau tiket fitur.
- Alat uji otomatis dan RAKIT yang sudah terpasang, bila ingin uji dijalankan langsung.

**Yang didapat**
- Dokumen rencana UAT dengan tabel skenario dan kolom tanda tangan penguji, juga dalam bentuk halaman web.
- Berkas uji otomatis untuk alur kerja utama.
- Rekaman video dan tangkapan layar asli sebagai bukti.
- Laporan ringkas: jumlah skenario, berapa yang otomatis dan manual, serta hasilnya.

## Tips dan batasan
- Skill ini tidak menggantikan uji manual oleh pengguna bisnis. Skenario yang belum otomatis tetap harus dicoba orang.
- Tidak cocok untuk uji kecil pada kode (unit test), karena itu bagian dari tahap pembuatan fitur.
- Tidak cocok untuk mengurus rilis. Untuk itu pakai skill rilis.
- Tidak cocok untuk proyek di luar RAKIT. Pakai `qa-uat-release`.
- Bila alat uji belum tersedia, skill hanya menyusun rencana dan menyatakan uji belum dijalankan.
