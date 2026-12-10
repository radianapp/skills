---
name: design-form-ux
source_hash: 9b4b9d4d78a3
generated: 2026-12-04
model: "claude-sonnet-5-5"
---

## Singkatnya
Skill ini membantu merancang dan memeriksa formulir (form) di web atau aplikasi agar mudah dipahami. Pemakai langsung tahu mana kolom yang wajib, mana yang boleh dikosongkan, dan mana yang cukup diisi salah satu.

## Untuk apa
Banyak formulir membuat orang bingung. Mereka tidak tahu kolom mana yang harus diisi. Akibatnya mereka salah isi, lalu gagal kirim berulang kali.

Skill ini memberi cara kerja agar formulir jelas sejak pandangan pertama. Isinya:

- Satu tanda yang konsisten untuk kolom wajib dan kolom tidak wajib.
- Pilihan "isi salah satu saja" dibuat sebagai pilihan tunggal (tab atau tombol pilih), bukan deretan kolom yang tampak harus diisi semua.
- Kolom yang berkaitan dikumpulkan dalam satu kelompok bernama.
- Contoh format ditampilkan sejak awal, sebelum orang salah mengisi.
- Pesan kesalahan muncul tepat di bawah kolom yang bermasalah. Isian yang sudah ditulis tidak hilang.
- Formulir tetap bisa dipakai oleh pembaca layar (alat bantu bagi tunanetra) dan lewat papan ketik.

## Dipakai di mana
- Saat membuat formulir baru yang rumit, misalnya formulir dengan beberapa sumber data.
- Saat meninjau formulir yang sudah ada.
- Saat pengguna mengeluh formulirnya membingungkan.

## Siapa yang memakai
Desainer, pengembang (developer), dan pemilik produk (product owner).

## Contoh kasus
Sebuah tim punya formulir impor data dengan empat cara memasukkan data. Pengguna bisa mengunggah berkas, memilih folder, menempel alamat web, atau menempel teks. Semua kolom tampil berderet. Pengguna mengira keempatnya harus diisi, lalu banyak yang gagal kirim.

Pemilik produk meminta skill ini meninjau formulir tersebut. Skill memetakan setiap kolom: wajib, pilih salah satu, bersyarat, atau opsional. Keempat sumber lalu dijadikan tab dengan keterangan "pilih salah satu". Kolom dikelompokkan, dan contoh format ditulis di bawah kolom yang rawan salah.

Hasilnya, pengguna tahu cukup mengisi satu sumber. Bila kirim gagal, tab yang dipilih dan isian mereka tetap ada.

## Mengapa perlu
Formulir yang membingungkan membuat orang cemas dan malas mengisi. Pekerjaan tim juga bertambah karena ada data yang salah atau tidak masuk. Dengan aturan yang jelas, kesalahan dicegah sebelum terjadi. Aturan itu juga membuat semua formulir di satu produk terasa seragam.

## Bekerja bersama skill lain
Skill ini memakai aturan tampilan proyek, misalnya `stack-dasa-ui` atau `stack-picocss`, supaya komponen kolom menandai wajib dan opsional secara otomatis. Selain itu skill ini berdiri sendiri.

## Bahan masuk dan hasil
**Yang perlu disiapkan:**
- Tujuan formulir.
- Daftar kolom beserta aturan isinya: wajib, opsional, bersyarat, atau pilih salah satu.
- Aturan proyek (`AGENTS.md`) dan sistem tampilan yang dipakai.

**Yang didapat:**
- Saran atau susunan formulir yang jelas, berkelompok, dan bisa dipakai semua orang.
- Daftar periksa cepat untuk menilai formulir lain.

## Tips dan batasan
- Skill ini masih berstatus draf (versi 0.1.0).
- Tidak cocok untuk desain tampilan akhir seperti warna dan gambar.
- Tidak cocok untuk mengatur logika di sisi server, misalnya aturan penyimpanan data.
- Makin lengkap aturan kolom yang Anda berikan, makin tepat hasilnya.
