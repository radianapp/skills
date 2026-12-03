---
name: stack-django-cotton
source_hash: 98a154fe1578
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini adalah panduan untuk membuat "potongan tampilan" yang bisa dipakai ulang di situs buatan Django, misalnya tombol, kartu, atau kotak peringatan. Tujuannya agar potongan itu rapi, tidak mudah rusak, dan aman.

## Untuk apa
Di sebuah situs web, tombol atau kartu yang sama sering muncul di banyak halaman. Kalau tiap halaman membuatnya sendiri, hasilnya tidak seragam dan susah diperbaiki.

Skill ini mengajarkan cara membuat satu potongan, lalu memakainya di mana saja. Cukup ubah di satu tempat, dan semua halaman ikut berubah.

Skill ini juga memuat daftar kesalahan yang sudah terbukti sering terjadi, lengkap dengan cara menghindarinya. Contohnya tombol yang gayanya hilang, atau judul halaman yang tidak berubah.

## Dipakai di mana
- Saat membuat, merapikan, atau memeriksa tampilan situs yang dibangun dengan Django (kerangka kerja web) dan Django-Cotton.
- Saat menyusun kerangka halaman, yaitu bagian atas, samping, dan bawah yang sama di semua halaman.
- Saat membuat potongan halaman yang bisa diperbarui sendiri tanpa memuat ulang seluruh halaman.
- Saat seseorang menyebut "django-cotton", "c-vars", atau "render_component".

## Siapa yang memakai
Pemakai utamanya pengembang (developer) dan perancang tampilan (designer). Staf atau manajer tidak perlu menjalankannya sendiri. Namun hasilnya terasa langsung: tampilan situs lebih seragam dan perubahan lebih cepat dikerjakan.

## Contoh kasus
Sebuah tim membangun aplikasi internal dengan puluhan halaman. Setiap halaman punya tombol "Simpan" yang dibuat sendiri-sendiri. Warnanya sedikit berbeda, dan ada yang tidak berfungsi dengan benar.

Tim memakai skill ini. Agen AI membuat satu komponen tombol yang aturannya sudah benar. Komponen itu bisa menerima pengaturan tambahan dari halaman tanpa bentrok dengan gaya bawaannya. Semua halaman lalu memakai tombol yang sama.

Hasilnya, tombol tampil seragam. Ketika warna merek berubah, tim cukup mengubahnya di satu tempat.

## Mengapa perlu
- **Seragam:** tampilan sama di semua halaman.
- **Hemat waktu:** perubahan dikerjakan sekali, bukan puluhan kali.
- **Menghindari kesalahan lama:** skill ini mencatat jebakan yang sudah terbukti, sehingga tim tidak mengulang trial and error.
- **Aman:** potongan tampilan ditulis tanpa kode yang diblokir oleh aturan keamanan peramban (browser).
- **Jujur:** laporan akhir harus menyebut bagian yang belum dicoba di browser.

## Bekerja bersama skill lain
- **stack-htmx:** skill lanjutan untuk bagian halaman yang bisa berubah tanpa memuat ulang seluruh halaman.
- **stack-dasa-ui:** sumber gaya visual (warna, bentuk tombol) yang dipakai potongan tampilan.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Berkas tampilan (template) Django milik proyek.
- Aturan gaya visual proyek (design system).
- Permintaan yang jelas, misalnya "buatkan komponen tombol dan jendela dialog".

**Yang didapat**
- Komponen tampilan yang bisa dipakai ulang.
- Kerangka halaman yang rapi.
- Komponen yang sesuai aturan keamanan peramban.
- Laporan singkat tentang apa yang belum diuji di browser.

## Tips dan batasan
- Ikuti aturan proyek Anda lebih dulu. Bila aturan proyek berbeda dengan skill ini, aturan proyek yang menang.
- Skill ini hanya untuk tampilan di sisi server Django. Jangan dipakai untuk aplikasi ponsel atau situs yang tidak memakai Django.
- Skill ini tidak cocok untuk proyek yang tidak memakai Django-Cotton.
- Nama gaya Dasa UI di contoh sudah dicek terhadap sumbernya, tetapi belum ditampilkan di browser. Jadi tampilan akhir tetap perlu dilihat langsung.
