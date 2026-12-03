---
name: stack-drf
source_hash: c69998ce60dd
generated: 2026-12-02
model: "default CLI"
---

## Singkatnya
Skill ini adalah panduan baku untuk membuat "pintu data" (API) sebuah aplikasi web berbasis Django. Lewat pintu itu, aplikasi lain atau program bisa mengambil dan mengirim data dengan aman, rapi, dan seragam.

## Untuk apa
Aplikasi sering perlu berbagi data dengan sistem lain, misalnya sistem mitra atau program buatan sendiri. Skill ini memastikan pintu data itu dibuat dengan cara yang sama setiap kali.

Isinya antara lain:
- **Format jawaban yang seragam.** Setiap jawaban, baik berhasil maupun gagal, punya susunan yang sama. Isinya status berhasil atau tidak, pesan yang mudah dibaca, data, keterangan kesalahan, dan nomor pelacak.
- **Kode status yang jujur.** Jika ada kesalahan, kodenya menunjukkan kesalahan itu. Tidak ada kasus "kelihatan berhasil padahal gagal".
- **Pemisahan data antar organisasi.** Pengguna hanya bisa melihat data organisasinya sendiri. Data organisasi lain dijawab "tidak ditemukan", jadi keberadaannya tidak bocor.
- **Pengamanan akses.** Pengguna masuk memakai kunci khusus (token). Ada juga pembatasan jumlah permintaan agar tidak dibanjiri.
- **Daftar panjang dibagi per halaman**, maksimal 100 data sekali tampil.
- **Dokumentasi otomatis** yang hanya boleh dibuka admin atau jaringan internal.

## Dipakai di mana
Dipakai saat membuat atau memeriksa pintu data pada aplikasi Django. Contohnya akses lewat kunci pribadi, integrasi dengan sistem lain, dan format jawaban atau pesan kesalahan.

Skill ini tidak untuk halaman web biasa yang dilihat orang di layar. Untuk itu ada skill lain.

## Siapa yang memakai
Pemakai langsungnya pengembang (developer) dan perancang sistem (architect). Staf dan manajer merasakan manfaatnya tidak langsung. Hasilnya lebih aman, lebih rapi, dan lebih mudah dirawat.

## Contoh kasus
Dina adalah pengembang di perusahaan yang melayani banyak klien. Mitra klien ingin menarik daftar dataset lewat program mereka. Dina memakai skill ini.

Hasilnya:
1. Setiap permintaan wajib membawa kunci dan menyebut organisasi mana yang dimaksud.
2. Jika kunci salah, jawabannya "tidak dikenali".
3. Jika pemakai bukan anggota organisasi itu, jawabannya "tidak berhak".
4. Jika data dari organisasi lain diminta, jawabannya "tidak ditemukan".
5. Jika isian salah, jawabannya memuat pesan per isian.
6. Daftar panjang dibagi per halaman.

Mitra bisa memakai jawaban itu tanpa tebak-tebakan. Data klien lain tetap aman.

## Mengapa perlu
- **Konsisten.** Semua pintu data memakai satu format. Pihak yang memakainya tidak perlu belajar ulang tiap kali.
- **Aman dari kebocoran.** Pemisahan data antar organisasi menjadi aturan wajib, bukan kebiasaan.
- **Mudah diperiksa.** Skill ini punya daftar periksa (checklist) sebelum pekerjaan dinyatakan selesai.
- **Jujur soal kelemahan.** Skill menyebut bahwa kunci bawaan punya keterbatasan: disimpan tanpa penyamaran dan tidak kedaluwarsa. Untuk data sensitif, skill menyarankan sistem kunci sendiri dan mencatat keputusannya.

## Bekerja bersama skill lain
- **stack-django:** Panduan dasar Django. Skill ini melengkapinya untuk bagian pintu data. Halaman web biasa tetap memakai stack-django.
- **stack-postgresql:** Menambah lapisan pengaman kedua untuk data yang sangat sensitif.
- **doc-api:** Dipakai untuk dokumentasi pintu data yang lebih lengkap.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Kebutuhan pintu data: data apa yang akan dibuka dan untuk siapa.
- Gambaran data (model) yang terkait.
- Aturan proyek yang sudah ada (AGENTS.md, CLAUDE.md, atau catatan keputusan). Jika berbeda dengan skill ini, aturan proyek yang dipakai.

**Yang didapat**
- Kode pintu data yang rapi, termasuk aturan siapa boleh mengakses.
- Alamat (URL) pintu data.
- Pengujian otomatis untuk berbagai situasi: berhasil, tanpa kunci, tidak berhak, tidak ditemukan, isian salah, dan data antar organisasi.
- Format jawaban dan pesan kesalahan yang seragam.

## Tips dan batasan
- **Tidak cocok untuk halaman web biasa.** Pakai stack-django untuk itu.
- **Aturan dasarnya untuk proyek yang mengutamakan tampilan web** (UI First), dengan pintu data sebagai pelengkap. Jika proyek mengutamakan pintu data (API First), perlu penyesuaian dan keputusannya dicatat.
- **Kunci bawaan punya batas.** Untuk integrasi sensitif atau banyak klien, rencanakan sistem kunci sendiri.
- **Dokumentasi otomatis jangan dibuka untuk umum.** Batasi hanya untuk admin atau jaringan internal.
