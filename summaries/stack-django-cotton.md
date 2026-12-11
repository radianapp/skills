---
name: stack-django-cotton
source_hash: 33b1821e6839
generated: 2026-12-10
model: "claude-sonnet-5-5"
---

## Singkatnya
Skill ini adalah panduan menyusun potongan tampilan halaman web yang bisa dipakai ulang, seperti tombol, kotak peringatan, dan kolom isian. Panduan ini khusus untuk aplikasi yang dibuat dengan Django dan Django-Cotton.

## Untuk apa
Halaman web punya banyak bagian yang berulang. Contohnya tombol "Simpan" atau kotak pesan error. Tanpa aturan, setiap orang membuatnya dengan cara berbeda. Hasilnya tampilan tidak seragam dan sulit dirawat.

Skill ini mengajarkan cara membuat bagian-bagian itu sekali, lalu memakainya di mana saja. Ia juga memuat daftar kesalahan yang sudah terbukti sering terjadi, beserta cara menghindarinya.

## Dipakai di mana
- Saat membuat atau merapikan tampilan aplikasi web berbasis Django.
- Saat menyusun kerangka halaman, seperti judul dan bagian atas halaman.
- Saat membuat potongan halaman yang diperbarui tanpa memuat ulang seluruh halaman.
- Saat meninjau tampilan yang sudah dibuat orang lain.
- Saat pengguna menyebut "django-cotton".

## Siapa yang memakai
- Pengembang (programmer) aplikasi web.
- Desainer yang ikut menyusun tampilan.

Staf dan manajer tidak memakainya langsung. Mereka merasakan hasilnya: aplikasi yang tampil seragam dan lebih cepat diperbaiki.

## Contoh kasus
Sebuah tim membuat aplikasi pengajuan cuti. Tombol "Simpan" tampil berbeda di tiga halaman. Di satu halaman, warnanya tidak mau berubah karena ada dua pengaturan gaya yang saling bertabrakan.

Pengembang memakai skill ini. Tombol dibuat sekali sebagai komponen standar. Pengaturan gayanya digabung dengan benar, sehingga tidak bertabrakan lagi. Semua halaman lalu memakai tombol yang sama.

Hasilnya, tampilan seragam. Saat warna tombol perlu diganti, cukup satu tempat yang diubah.

## Mengapa perlu
- Tampilan konsisten di seluruh aplikasi.
- Perubahan cukup dilakukan di satu tempat.
- Kesalahan umum bisa dihindari sejak awal.
- Aplikasi tetap lolos aturan keamanan peramban (browser). Skill ini melarang penulisan kode kecil yang disisipkan langsung di halaman, karena bisa diblokir.
- Aturan kerja jelas, jadi hasil antar pengembang lebih seragam.

## Bekerja bersama skill lain
- `stack-htmx`: skill lanjutan untuk membuat bagian halaman yang berubah tanpa memuat ulang.
- `stack-dasa-ui`: sumber gaya visual, seperti warna dan bentuk tombol, yang dipakai di contoh komponen.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Template (kerangka halaman) Django yang sudah ada, atau rencana halaman baru.
- Panduan gaya visual proyek (design system).

**Yang didapat**
- Komponen tampilan yang siap dipakai ulang, seperti tombol, label, kotak peringatan, dan kolom isian.
- Kerangka halaman yang aman dari pemblokiran keamanan peramban.
- Daftar periksa untuk memastikan pekerjaan sudah benar.

## Tips dan batasan
- Panduan ini hanya untuk sisi server Django. Skill ini tidak cocok untuk aplikasi dengan teknologi lain.
- Aturan khusus proyek menang bila berbeda dari skill ini.
- Contoh gaya visual sudah dicek terhadap sumbernya, tetapi belum ditampilkan di peramban. Cek hasilnya di layar sebelum dinyatakan selesai.
- Skill ini tidak membuat desain visual dari nol, tidak membuat fitur server, dan tidak mengurus basis data.
