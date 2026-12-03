---
name: stack-alpinejs
source_hash: a0fd1c271aa0
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini berisi aturan untuk membuat bagian halaman web yang bisa bergerak ringan, misalnya menu yang terbuka-tutup atau tab yang berpindah. Aturannya dibuat supaya tetap aman di situs yang memasang penjagaan keamanan ketat.

## Untuk apa
Halaman web sering butuh gerakan kecil. Contohnya tombol "Aksi" yang membuka daftar pilihan, tab "Profil" dan "Lain", lipatan jawaban (accordion), atau penghitung huruf di kolom isian.

Skill ini memandu pembuatannya memakai alat bernama Alpine.js (alat bantu untuk gerakan kecil di halaman). Skill ini juga menjaga agar gerakan itu:

- tidak diblokir penjagaan keamanan situs,
- bisa dibaca pembaca layar untuk penyandang disabilitas,
- tidak bentrok dengan alat pengirim data ke server (HTMX).

## Dipakai di mana
Dipakai di halaman web yang dibuat di sisi server (Django, Laravel, Rails). Situs ini punya aturan keamanan ketat tentang kode yang boleh jalan di browser (disebut CSP).

Skill ini muncul saat ada permintaan membuat gerakan kecil di halaman, atau saat pemakai menyebut Alpine.js, x-data, x-show, atau x-cloak.

## Siapa yang memakai
Pembuat aplikasi (developer) dan perancang tampilan (designer). Staf non-teknis tidak memakainya langsung, tetapi merasakan hasilnya: halaman yang responsif dan aman.

## Contoh kasus
Bu Sari mengelola halaman profil karyawan di aplikasi internal. Ia ingin ada tab "Profil" dan "Lain", serta tombol "Aksi" yang membuka daftar Edit dan lainnya.

Developer mencoba cara biasa, tetapi semua tombol mati. Penyebabnya, penjagaan keamanan situs memblokir cara kerja Alpine standar.

Skill ini menunjukkan jalan keluarnya: pakai versi khusus yang aman, dan simpan logika di satu berkas terpisah. Hasilnya, tab dan menu berfungsi, penjagaan keamanan tidak dilonggarkan, dan pembaca layar tetap bisa membacanya.

## Mengapa perlu
Tanpa panduan ini, developer biasanya melonggarkan penjagaan keamanan agar gerakan jalan. Itu membuka celah.

Skill ini juga mencatat kesalahan yang sudah terbukti terjadi:

- Tombol mati tanpa penyebab yang jelas.
- Form tertutup padahal isiannya ditolak server.
- Elemen yang seharusnya tersembunyi berkedip saat halaman dibuka.

Dengan daftar jebakan dan perbaikannya, waktu mencari kesalahan jadi lebih singkat.

## Bekerja bersama skill lain
- **stack-htmx**: mengurus pengiriman dan pemuatan data ke server. Skill ini hanya mengurus gerakan tampilan.
- **stack-dasa-ui**: bila dialog, notifikasi, atau menu sudah ada di sistem desain proyek, yang itu dipakai. Skill ini tidak membuatnya ulang.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Templat halaman (kerangka HTML) yang akan diberi gerakan.
- Pengetahuan tentang aturan keamanan (CSP) yang dipakai situs.

**Yang didapat**
- Komponen gerakan (tab, menu, lipatan, penghitung) yang sesuai aturan dan aman.
- Daftar periksa untuk memastikan semuanya benar.
- Laporan yang menyebut bagian yang belum diuji di browser.

## Tips dan batasan
- Bila kebutuhan cukup dengan elemen bawaan browser (misalnya `<details>` untuk lipatan dan `<dialog>` untuk kotak dialog), pakai itu saja. Alpine tidak perlu ditambah.
- Skill ini tidak cocok untuk aplikasi besar dengan banyak data yang saling terkait (satu halaman yang bertindak seperti aplikasi penuh).
- Skill ini tidak untuk menyimpan atau memuat data dari server. Itu tugas HTMX atau form biasa.
- Beberapa fitur belum diuji di versi aman ini. Navigasi tab dengan tombol panah juga belum diuji.
