---
name: doc-html-render
source_hash: 1f4eaef03386
generated: 2026-12-06
model: "claude-sonnet-5-5"
---

## Singkatnya
Skill ini mengubah dokumen tulisan biasa (misalnya PRD, laporan, atau catatan keputusan) menjadi satu halaman web yang rapi. Halaman itu bisa dibuka di browser, dibagikan, dan dicetak.

## Untuk apa
Dokumen kerja biasanya ditulis dalam format teks polos. Format ini bagus untuk disimpan, tetapi kurang nyaman dibaca oleh orang non-teknis.

Skill ini mengubahnya menjadi halaman yang enak dibaca. Halaman itu punya:
- daftar isi di samping yang dibuat otomatis dari judul bab dan sub bab;
- pilihan tampilan terang atau gelap;
- tombol untuk memperbesar atau memperkecil huruf;
- tombol layar penuh;
- tombol cetak.

Ada juga tombol untuk mengubah halaman kembali menjadi teks polos. Hasilnya bisa diunduh atau dilihat dulu.

Hasilnya satu file saja. Tidak perlu internet untuk membukanya.

## Dipakai di mana
- Setelah skill lain selesai membuat dokumen, misalnya PRD, user story, atau catatan keputusan teknis.
- Saat Anda meminta dokumen "versi HTML", "bisa dibuka di browser", atau "rapi untuk dibagikan atau dicetak".
- Saat tim ingin memastikan halaman tidak ketinggalan zaman dibanding tulisan aslinya. Ada pemeriksaan otomatis untuk ini.

## Siapa yang memakai
- Penulis dokumen dan pemilik produk.
- Manajer produk.
- Arsitek dan developer.
- Pembaca dokumen, seperti staf dan manajer, menerima hasilnya tanpa perlu memakai skill ini.

## Contoh kasus
Sari adalah pemilik produk. Ia baru selesai menyusun dokumen kebutuhan aplikasi cuti. Dokumen itu berbentuk teks polos, jadi atasannya kesulitan membacanya.

Sari meminta, "Jadikan dokumen cuti ini versi HTML yang bisa dicetak." Skill membuat satu file halaman dengan daftar isi di samping, lengkap dengan tombol tema, ukuran huruf, dan cetak.

Sari mengirim file itu lewat email. Atasannya membukanya di browser, membaca dengan huruf lebih besar, lalu mencetaknya untuk rapat.

## Mengapa perlu
- Semua dokumen tampil seragam dan rapi.
- Pembaca non-teknis bisa membuka dokumen tanpa aplikasi khusus.
- Satu file bisa dilampirkan di email atau disimpan sebagai arsip.
- Isi halaman selalu berasal dari tulisan aslinya, jadi keduanya tidak akan berbeda.
- Dokumen dianggap belum tentu aman. Isi yang bisa menjalankan program tersembunyi dibuang, dan halaman punya pengaman sendiri.

## Bekerja bersama skill lain
- Skill penghasil dokumen, seperti `product-prd`, `product-user-story`, dan `arch-adr`, membuat isi dokumennya. Skill ini lalu merapikannya menjadi halaman.
- `stack-dasa-ui` menjadi acuan gaya tampilan Dasa UI v2. Skill ini bisa memakai gaya tersebut.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Satu file dokumen teks (atau satu folder berisi banyak dokumen) yang judul bab dan sub babnya sudah rapi.
- Bila ingin gaya khusus organisasi: file pengaturan tampilan project, misalnya nama proyek, logo, dan tema.

**Yang didapat**
- Satu file halaman web mandiri di samping dokumen aslinya.
- Catatan dari proses, misalnya gambar yang tidak dimuat atau isi berbahaya yang dibuang.

## Tips dan batasan
- Jangan mengubah halaman hasilnya secara langsung. Ubah dokumen aslinya, lalu buat ulang halamannya.
- Gambar dari alamat internet tidak ditampilkan, tetapi diganti tautan. Ini demi keamanan.
- Diagram teknis hanya tampil sebagai gambar bila alat tambahan terpasang. Jika tidak, tampil sebagai teks kode.
- Skill ini baru diuji di Linux dan browser Chromium. Windows, Firefox, dan Safari belum diuji.
- Tidak cocok untuk membuat website atau aplikasi web.
