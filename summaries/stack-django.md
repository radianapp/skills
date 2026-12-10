---
name: stack-django
source_hash: c0ac29e5f363
generated: 2026-12-09
model: "claude-sonnet-5-5"
---

## Singkatnya
Skill ini adalah panduan kerja untuk membuat aplikasi web dengan Django 6 (alat pembuat situs web berbahasa Python). Isinya aturan agar kodenya rapi, aman, dan mudah dipasang di server.

## Untuk apa
Skill ini membuat pekerjaan pembuatan aplikasi web lebih seragam. Panduannya mencakup:
- Cara menata folder dan berkas proyek.
- Cara menulis bagian data, tampilan halaman, dan formulir.
- Cara memisahkan pengaturan untuk tahap pengembangan, uji coba (staging), dan produksi (dipakai pengguna sungguhan).
- Aturan keamanan.
- Cara menaikkan versi dari Django 5.2 ke Django 6.
- Cara memasang aplikasi ke server memakai Docker (cara membungkus aplikasi agar jalan sama di mana pun) atau cara biasa.

Prinsip utamanya: tulis kode yang jelas, bukan yang rumit. Letakkan aturan bisnis di tempat khusus, bukan di halaman. Periksa isian pengguna sedini mungkin. Pakai fitur bawaan dulu sebelum menambah paket lain.

## Dipakai di mana
- Aplikasi web yang halamannya dibuat di server, bukan aplikasi yang berat di sisi peramban.
- Proyek baru maupun proyek lama yang sedang dirapikan atau dinaikkan versinya.
- Aplikasi yang dipakai banyak organisasi sekaligus dalam satu sistem (multi-tenant), dengan data yang dipisahkan antar pemakai.

## Siapa yang memakai
Pemakai langsungnya adalah pengembang (developer) dan perancang sistem (architect), termasuk asisten AI yang membantu mereka menulis kode. Manajer dan staf tidak memakainya langsung. Mereka merasakan hasilnya: aplikasi yang lebih rapi, lebih aman, dan lebih mudah dirawat.

## Contoh kasus
Sari adalah pengembang di sebuah tim kecil. Tim butuh modul "artikel" untuk portal internal. Sari meminta asisten AI membuatnya. Asisten membaca skill ini lalu membuat modul dengan susunan folder baku. Aturan penyimpanan dan pengolahan artikel ditaruh di tempat khusus. Pengaturan untuk uji coba dan produksi dipisah, dan berkas contoh pengaturan (`.env.sample`) disiapkan tanpa kata sandi asli. Terakhir, asisten menyiapkan berkas untuk Docker. Hasilnya, kode Sari mudah dibaca rekan satu tim. Pemasangan ke server pun mengikuti urutan yang sama setiap kali.

## Mengapa perlu
- Aplikasi yang dibuat oleh orang berbeda tetap punya struktur yang sama.
- Kesalahan umum, seperti kata sandi tersimpan di kode atau halaman yang tidak dijaga, dicegah lewat daftar periksa keamanan.
- Uji coba dibuat semirip mungkin dengan produksi, sehingga masalah ketahuan sebelum aplikasi dirilis.
- Pemasangan mengikuti urutan baku: bangun dari daftar paket yang terkunci, jalankan perubahan database sekali saja, lalu cek kesehatan aplikasi.
- Versi yang dituju jelas: Django 6.2 (dukungan jangka panjang), dengan Django 6.1 dipakai sementara sampai versi itu rilis.

## Bekerja bersama skill lain
- **stack-drf**: dipakai bila aplikasi perlu pintu data untuk sistem lain (REST API).
- **stack-celery**: mengurus tugas yang berjalan di latar belakang, misalnya kirim email massal.
- **ops-deploy-vps**: panduan memasang ke server tanpa Docker, termasuk pengamanan server.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Proyek Django yang sudah ada, atau gambaran fitur yang mau dibuat.
- Aturan khusus proyek (berkas `AGENTS.md`, `CLAUDE.md`, atau catatan keputusan teknis). Aturan ini didahulukan bila berbeda dengan skill.

**Yang didapat**
- Kode Django yang mengikuti pola skill, lengkap dengan pengujian.
- Berkas pemasangan Docker bila diminta.
- Berkas contoh pengaturan (`.env.sample`) yang lengkap dan tanpa data rahasia.

## Tips dan batasan
- Perintah di server, seperti menjalankan Docker atau mengatur layanan, tidak dijalankan oleh asisten AI. Pengguna sendiri yang menjalankannya.
- Sebelum menaikkan versi Django, periksa dulu apakah semua paket tambahan sudah mendukung versi barunya. Jangan memaksa pemasangan.
- Skill ini TIDAK cocok untuk API data (pakai stack-drf), tugas latar belakang (pakai stack-celery), atau proyek yang tidak memakai Django.
- Skill ini bertumpu pada kombinasi tertentu: Django, HTMX, PicoCSS, PostgreSQL, Redis, Celery, dan penyimpanan S3/MinIO. Bila tumpukan teknologi proyek berbeda, sesuaikan dulu.
