---
name: doc-html-render
source_hash: 7325fdc3ce0e
generated: 2026-12-10
model: "claude-sonnet-5-5"
---

## Singkatnya
Skill ini mengubah dokumen tulisan biasa (seperti PRD, laporan, atau catatan keputusan) menjadi satu halaman web yang rapi. Halaman itu mudah dibaca, dibagikan, dan dicetak.

## Untuk apa
Dokumen kerja sering ditulis dalam format teks sederhana yang tampilannya polos. Skill ini mengubahnya menjadi halaman yang enak dilihat.

Halaman hasilnya punya:
- daftar isi di samping yang otomatis mengikuti bab dan sub bab;
- pilihan tampilan terang atau gelap;
- tombol untuk memperbesar atau memperkecil huruf;
- tombol layar penuh dan tombol cetak.

Hasilnya satu file. File itu bisa dibuka tanpa internet, dilampirkan di email, atau disimpan sebagai arsip.

## Dipakai di mana
- Setelah dokumen selesai ditulis dan siap dibaca orang.
- Saat ada permintaan seperti "buat versi HTML", "bisa dibuka di browser", atau "rapi untuk dibagikan dan dicetak".
- Saat ingin memeriksa apakah versi halaman web sudah ketinggalan dari tulisan aslinya.

## Siapa yang memakai
Penulis dokumen, pemilik produk, manajer produk, arsitek, dan pengembang. Pembaca hasilnya bisa siapa saja, termasuk staf dan manajer yang tinggal membuka filenya.

## Contoh kasus
Sari adalah manajer produk. Ia baru menyelesaikan dokumen kebutuhan fitur cuti karyawan dalam bentuk teks polos. Pimpinan sulit membacanya karena tampilannya hanya teks panjang.

Sari meminta agen membuat versi HTML. Agen menjalankan skill ini. Beberapa saat kemudian muncul satu file halaman web dengan daftar isi di samping, warna sesuai identitas perusahaan, dan tombol cetak.

Sari mengirim file itu lewat email. Pimpinan membukanya langsung di browser dan mencetak bagian yang dibutuhkan.

## Mengapa perlu
- **Tampilan seragam.** Semua dokumen proyek terlihat sama rapi dan sesuai gaya organisasi.
- **Tulisan asli tetap jadi acuan.** Perubahan isi dilakukan di dokumen aslinya, lalu halaman dibuat ulang. Jadi isi keduanya tidak pernah berbeda.
- **Aman.** Isi berbahaya yang mungkin terselip di dokumen, misalnya kode tersembunyi, dibuang dan diblokir. Dokumen dari agen atau orang lain tetap aman dibuka.
- **Bisa dicek otomatis.** Ada pemeriksaan untuk memastikan halaman web tidak ketinggalan dari tulisan aslinya.

## Bekerja bersama skill lain
- **Skill penghasil dokumen** (misalnya skill PRD atau ADR): menulis dokumennya. Skill ini menutup pekerjaan mereka dengan membuat versi halaman web.
- **stack-dasa-ui**: menjadi acuan gaya tampilan Dasa UI yang dipakai skill ini.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Satu dokumen tulisan yang sudah final, atau satu folder berisi banyak dokumen. Judul dan bab-babnya harus rapi.
- Pilihan, bila perlu: logo, nama proyek, dan tema warna. Semuanya bisa diatur sekali per proyek dan dipakai terus.

**Yang didapat**
- Satu file halaman web mandiri untuk setiap dokumen, disimpan di samping dokumen aslinya.
- Catatan bila ada masalah. Misalnya gambar yang tidak bisa dimuat, diagram yang gagal dibuat, atau isi berbahaya yang dibuang.
- Di halaman ada tombol untuk mengubah tampilan kembali menjadi teks, yang bisa diunduh atau dilihat dulu.

## Tips dan batasan
- Jangan mengubah file halaman web secara langsung. Ubah dokumen aslinya, lalu buat ulang halamannya.
- Gambar dari alamat internet tidak ditampilkan. Gambar diganti tautan demi keamanan, jadi simpan gambar di komputer.
- Diagram teknis hanya jadi gambar bila alat tambahan terpasang. Jika tidak, diagram tampil sebagai teks. Skill ini baru diuji di Linux dengan browser Chromium, belum di Windows, Firefox, atau Safari.
- Skill ini **tidak cocok** untuk membuat situs web atau aplikasi. Ia hanya mengubah dokumen menjadi halaman baca.
