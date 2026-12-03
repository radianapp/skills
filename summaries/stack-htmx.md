---
name: stack-htmx
source_hash: c631974f0cf4
generated: 2026-12-02
model: "default CLI"
---

## Singkatnya
Skill ini adalah panduan agar halaman web bisa diperbarui sebagian, tanpa memuat ulang seluruh halaman. Contohnya kolom pencarian yang langsung menampilkan hasil saat diketik. Panduan ini dibuat supaya cara membangunnya aman dan tidak "mati diam-diam".

## Untuk apa
Sebagian halaman web terasa lambat karena seluruh halaman dimuat ulang setiap kali ada aksi kecil. Skill ini membantu tim teknis membuat halaman yang lebih hidup dengan cara yang sederhana. Server mengirim potongan tampilan siap pakai. Halaman hanya mengganti bagian yang perlu.

Skill ini memuat langkah penyiapan, pola yang sering dipakai, dan daftar jebakan yang sudah diuji di browser sungguhan. Pola yang dicakup antara lain:

- tambah, ubah, dan hapus data;
- pencarian langsung;
- daftar yang memuat lebih banyak isi saat digulir;
- jendela pop-up (dialog);
- pemeriksaan isian saat pengguna mengetik;
- pesan notifikasi singkat (toast);
- pembaruan berkala.

## Dipakai di mana
Skill ini dipakai pada aplikasi web yang dibangun dengan Django (kerangka kerja pembuat situs) dan HTMX (alat penambah interaksi). Skill ini dipakai saat tim ingin menambah interaksi pada halaman, mengubah sebagian tampilan, atau memeriksa kode yang memakai atribut `hx-*`.

## Siapa yang memakai
Pemakai langsungnya adalah developer (pembuat aplikasi), termasuk asisten AI yang membantu mereka. Manajer dan staf tidak menjalankannya. Mereka merasakan hasilnya: halaman yang lebih cepat, lebih jarang error, dan lebih aman.

## Contoh kasus
Bu Rina mengelola daftar karyawan di aplikasi internal kantor. Setiap kali mencari nama, seluruh halaman dimuat ulang dan terasa lambat. Developer lalu memakai skill ini untuk membuat pencarian langsung. Saat Bu Rina mengetik, hanya tabel yang berganti.

Skill ini juga mengingatkan satu jebakan. Jika formulir diisi salah, pesan kesalahan bisa tidak muncul sama sekali. Karena sudah tahu, developer mengatur agar pesan itu tampil. Hasilnya, pencarian terasa cepat dan kesalahan isian langsung terlihat.

## Mengapa perlu
HTMX punya beberapa kebiasaan yang tidak terduga. Tanpa panduan, hal-hal ini sering lolos sampai aplikasi dipakai:

- Pesan kesalahan formulir tidak tampil.
- Tombol terasa "tidak bereaksi".
- Halaman login muncul di tengah halaman lain saat sesi habis.
- Fitur mati diam-diam karena aturan keamanan browser.

Skill ini mengumpulkan semua jebakan itu beserta cara mengatasinya. Skill ini juga menekankan keamanan. Setiap potongan halaman harus memeriksa izin pemakai dan kepemilikan data di sisi server. Isi tulisan buatan pengguna juga harus diberi pengaman agar tidak disalahgunakan.

## Bekerja bersama skill lain
- **stack-pytest-django**: dipakai setelahnya untuk menulis pengujian otomatis di setiap titik layanan, termasuk kasus gagal dan akses data milik orang lain.

Skill ini tidak bergantung pada skill lain untuk bisa dipakai.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Kode tampilan dan templat halaman dari aplikasi Django yang sudah ada.
- Aturan atau keputusan teknis proyek, bila ada. Aturan proyek menang jika berbeda dengan skill ini.

**Yang didapat**
- Tampilan yang mengembalikan potongan halaman siap pakai.
- Templat dengan atribut HTMX yang benar.
- Daftar periksa sebelum aplikasi dirilis, supaya tidak ada langkah penting yang terlewat.

## Tips dan batasan
- Skill ini **tidak cocok** untuk aplikasi satu halaman (SPA) yang bertukar data dalam format JSON.
- Skill ini mencakup HTMX versi 2. HTMX versi 4 belum dicakup.
- Pakai daftar periksa di bagian akhir skill sebelum aplikasi dirilis. Daftar itu menangkap kelalaian yang sering terjadi.
- Setiap titik layanan sebaiknya punya pengujian. Minimal untuk kasus berhasil, belum login, data milik orang lain, dan isian salah.
