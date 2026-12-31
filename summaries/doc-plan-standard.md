---
name: doc-plan-standard
source_hash: eb9580ad8b3f
generated: 2026-12-31
model: "claude-haiku-5-5"
---

## Singkatnya

Skill ini menata dokumen perencanaan proyek agar rapi, konsisten, dan mudah dicari. Semua dokumen rencana disimpan dalam satu folder dengan nama yang tetap.

## Untuk apa

Skill ini membuat dokumen perencanaan proyek mudah ditemukan. Dokumen seperti visi, kebutuhan produk, daftar cerita pengguna, dan rencana uji disimpan dalam satu folder datar. Setiap berkas diberi nomor urut dua digit, mulai dari 00 sampai 99, sehingga urutan bacanya jelas.

Skill ini juga menjaga agar halaman depan proyek (berkas `README.md` di folder utama) tidak penuh berkas lepas. Halaman itu berisi daftar isi yang mengarah ke setiap dokumen.

Ada tiga hal penting:
- Versi dokumen dicatat di dalam dokumen, bukan di nama berkas.
- Hasil tampilan web disimpan di folder terpisah yang tidak ikut disimpan dalam riwayat proyek.
- Berkas lama tidak dihapus. Berkas itu dipindahkan ke folder arsip.

## Dipakai di mana

Skill ini dipakai di dua kondisi:
- **Proyek baru:** membuat struktur folder dokumentasi dari awal.
- **Proyek lama:** merapikan dokumen yang tercecer di folder utama atau di banyak subfolder.

Skill ini juga bisa dipakai untuk memeriksa apakah proyek sudah mengikuti standar. Hasilnya berupa daftar temuan yang ditandai "Lulus" atau "Perlu Perbaikan".

Skill ini tidak menulis isi dokumen. Isi kebutuhan produk, cerita pengguna, dan keputusan teknis ditulis oleh skill lain.

## Siapa yang memakai

Skill ini dirancang untuk peran berikut:
- Manajer produk
- Arsitek sistem
- Penulis dokumentasi
- Pengembang
- Agen AI yang mengatur pekerjaan (lead agent)

## Contoh kasus

Budi mengelola sebuah aplikasi yang dokumennya tersebar. Ada berkas rencana di folder utama, beberapa subfolder di `docs`, dan dua versi kebutuhan produk yang namanya hampir sama. Tim baru sering bingung mana yang terbaru.

Budi meminta agen AI merapikan dokumen dengan skill ini. Agen memindahkan versi terbaru setiap dokumen ke folder `docs/plan/` dengan nama tetap. Berkas lama dipindahkan ke folder arsip. Agen juga memperbarui daftar isi di `README.md`.

Hasilnya, tim baru bisa membuka satu folder dan langsung tahu urutan bacanya. Tidak ada berkas yang hilang.

## Mengapa perlu

Dokumen perencanaan sering berubah dan berpindah tempat. Tanpa aturan, orang mudah membuat salinan baru dengan nama yang mirip. Akibatnya, tim bekerja dengan versi yang sudah usang.

Skill ini memberi satu aturan yang sama untuk semua proyek. Pengunjung baru dan agen AI bisa langsung menemukan pintu masuk proyek tanpa bertanya.

## Bekerja bersama skill lain

- **doc-html-render:** mengubah dokumen menjadi halaman web yang rapi untuk dibaca atau dicetak. Skill ini dijalankan setelah struktur siap.
- **product-prd, product-user-story, arch-adr:** menulis isi dokumen kebutuhan produk, cerita pengguna, dan keputusan teknis. Skill ini hanya menentukan lokasi dan nama berkasnya.

## Bahan masuk dan hasil

**Yang perlu disiapkan**
- Folder proyek yang akan dirapikan, atau permintaan untuk membuat struktur baru.
- Nama proyek dan identitas visual, seperti logo singkat dan ikon, bila ingin tampilan web yang sesuai.
- Riwayat perubahan dari sistem versi, bila tersedia. Ini bersifat opsional.

**Yang didapat**
- Folder `docs/plan/` dengan dokumen yang diberi nomor urut.
- `README.md` dengan daftar isi yang menautkan setiap dokumen.
- `.gitignore` yang mengecualikan folder hasil tampilan web.
- Berkas `.doc-html-render.yaml` untuk pengaturan tampilan web.
- Folder arsip untuk berkas lama.

## Tips dan batasan

- Jalankan mode audit dulu untuk melihat kondisi proyek. Setelah itu, rapikan dengan mode migrasi.
- Skill ini tidak pernah menghapus berkas. Pastikan tim memeriksa folder arsip sebelum menghapus apa pun secara manual.
- Skill ini tidak cocok untuk mengubah tampilan dokumen menjadi halaman web. Gunakan `doc-html-render` untuk itu.
- Skill ini tidak cocok untuk menulis isi kebutuhan produk atau keputusan teknis. Gunakan skill yang sesuai untuk itu.
