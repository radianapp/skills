---
name: stack-dasa-ui
source_hash: de1019bc03b2
generated: 2026-12-08
model: "claude-sonnet-5-5"
---

## Singkatnya
Skill ini memandu pembuatan dan pemeriksaan tampilan halaman web agar rapi dan seragam. Acuannya satu set aturan desain bernama Dasa UI versi 3.

## Untuk apa
Tampilan aplikasi sering berantakan. Warna beda-beda, form terlalu lebar, tombol tidak konsisten. Skill ini menjaga semuanya tetap seragam.

Ia memastikan beberapa hal:
- Warna dan jarak memakai satuan yang sudah disediakan, bukan angka karangan sendiri.
- Form tidak melebar sampai ujung layar dan setiap kolom isian punya label.
- Konfirmasi seperti "Yakin hapus?" tampil sebagai kotak dialog yang rapi (bukan jendela bawaan browser yang kaku).
- Halaman bisa dipakai orang dengan keterbatasan penglihatan atau yang hanya memakai keyboard.
- Tema terang dan gelap bisa berganti, begitu pula pilihan warna utama (ada tujuh).

## Dipakai di mana
- Saat membuat halaman web baru, misalnya login, dashboard, daftar data, atau form.
- Saat meninjau halaman yang sudah ada.
- Hanya untuk proyek yang memakai Dasa UI versi 3.
- Tidak untuk proyek dengan sistem desain lain.

## Siapa yang memakai
Pemakai langsungnya pengembang dan desainer. Staf dan manajer menikmati hasilnya, yaitu aplikasi yang konsisten, mudah dipakai, dan lebih ramah bagi semua orang.

## Contoh kasus
Bu Rina mengelola aplikasi keanggotaan koperasi. Halaman pendaftaran anggotanya melebar sepanjang layar, kolomnya tanpa label, dan tombol hapus memunculkan jendela peringatan bawaan browser yang tampilannya kaku.

Pengembang memakai skill ini. Form dibuat lebih sempit dan dikelompokkan, misalnya "Data anggota". Setiap kolom diberi label. Kolom yang salah diisi menampilkan pesan error yang jelas dan tetap terlihat sampai diperbaiki. Konfirmasi hapus berubah menjadi kotak dialog yang rapi, dan satu tombol utama tampil menonjol.

Hasilnya, halaman terlihat konsisten dengan halaman lain dan bisa dipakai staf yang hanya memakai keyboard.

## Mengapa perlu
- Tampilan seragam membuat pengguna cepat paham dan tidak bingung.
- Pekerjaan tidak diulang. Aturan sudah ada, jadi tidak perlu menciptakan gaya baru setiap halaman.
- Skill ini mencatat bagian yang belum tersedia di Dasa UI versi 3, misalnya menu samping dan peringatan. Pengembang tahu mana yang harus ditambal sendiri dan tidak menebak-nebak.
- Laporan akhir harus jujur. Jika tampilan belum dilihat di browser, hal itu harus disebut.

## Bekerja bersama skill lain
- **design-wireframe-spec**: menyusun rancangan layar lebih dulu. Skill ini lalu mewujudkannya dengan gaya Dasa UI.
- **stack-django-cotton** dan **stack-htmx**: skill ini menyinggung keduanya sebagai teknologi yang bisa dipadukan. Perannya menyusun potongan halaman dan membuat halaman bereaksi tanpa dimuat ulang.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Template atau halaman proyek yang akan dibuat atau diperiksa.
- Kebutuhan layar atau komponen, misalnya "halaman login dan dashboard".
- Keterangan versi Dasa UI yang dipakai proyek.
- Berkas Dasa UI versi 3 (gaya tampilan dan skrip kecilnya).

**Yang didapat**
- Halaman atau komponen yang sesuai aturan Dasa UI versi 3.
- Catatan bagian yang kurang di Dasa UI dan ditambal di kode aplikasi.
- Laporan pemeriksaan: aksesibilitas, tampilan di layar kecil, tema gelap, dan mode padat.

## Tips dan batasan
- **Tidak cocok** untuk proyek yang memakai sistem desain lain. Proyek yang masih memakai Dasa UI versi 2 juga tidak cocok. Versi 3 bukan pembaruan yang langsung kompatibel. Ada panduan migrasi untuk pindah.
- Jangan mencampur versi 2 dan versi 3 di satu halaman, karena tampilannya bisa bentrok.
- Skill ini disusun dari membaca kode sumber, bukan dari melihat tampilan di browser. Kontras warna dan tampilan akhir tetap perlu dicek langsung sebelum dinyatakan lolos.
- Untuk daftar data, form besar sebaiknya dibuka di halaman tersendiri. Kotak dialog hanya untuk isian singkat, paling banyak tiga kolom.
