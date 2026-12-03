---
name: tool-context7
source_hash: 08dd16bffbc8
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini membuat asisten AI membaca buku panduan resmi terbaru dari sebuah perangkat lunak sebelum menjawab. Jadi jawabannya tidak bergantung pada ingatan lama yang bisa sudah ketinggalan zaman.

## Untuk apa
Perangkat lunak yang dipakai untuk membangun aplikasi sering berubah. Cara memakainya bulan lalu bisa berbeda dari cara memakainya hari ini.

Asisten AI punya ingatan yang berhenti di satu titik waktu. Ia bisa memberi jawaban yang dulu benar, tetapi sekarang sudah salah.

Skill ini memecahkan masalah itu. Asisten diminta membuka panduan terbaru lewat layanan bernama Context7. Panduan itu dicocokkan dengan versi yang dipakai di proyek Anda.

## Dipakai di mana
- Saat membuat aplikasi dan perlu tahu cara memasang atau mengatur sebuah pustaka (kumpulan kode siap pakai buatan pihak lain).
- Saat meminta contoh kode yang memakai pustaka tertentu.
- Saat menyebut versi tertentu, misalnya "versi 15".
- Skill ini butuh layanan Context7 terpasang di alat AI Anda. Jika tidak ada, asisten akan mengatakannya terus terang.

## Siapa yang memakai
Terutama pengembang (orang yang menulis program) dan arsitek (orang yang merancang susunan sistem). Staf dan manajer ikut diuntungkan karena hasil kerja tim lebih sedikit salah.

## Contoh kasus
Rina adalah pengembang di sebuah tim kecil. Ia bertanya, "Bagaimana mengatur middleware di Next.js 15?"

Asisten lebih dulu melihat berkas proyek untuk memastikan versi yang terpasang. Lalu ia mencari panduan Next.js yang cocok lewat Context7. Ia mengambil bagian yang menjawab pertanyaan Rina.

Jawabannya disertai contoh kode. Asisten juga menyebut nama pustaka dan versi yang dirujuk. Rina bisa langsung memakainya, tanpa takut cara itu sudah usang.

## Mengapa perlu
- Jawaban cocok dengan versi yang benar-benar dipakai.
- Pekerjaan tidak terbuang karena mengikuti cara lama.
- Asisten jujur tentang sumbernya. Ia hanya bilang "dari Context7" bila pengambilan benar-benar berhasil.
- Data rahasia aman. Kode klien, kata sandi, dan kunci akses tidak dikirim ke layanan luar.
- Isi panduan hanya dibaca sebagai bahan rujukan. Asisten tidak menjalankan perintah yang terselip di dalamnya.

## Bekerja bersama skill lain
- Skill `stack-*` (aturan teknologi yang dipakai proyek, misalnya `stack-django`): bila isi panduan berbeda dari aturan proyek, aturan proyek yang menang. Perbedaannya tetap dilaporkan.
- Selain itu, skill ini berdiri sendiri.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Pertanyaan tentang pustaka atau kerangka kerja tertentu.
- Versi yang dipakai. Bila tidak disebut, asisten mencarinya di berkas proyek.
- Layanan Context7 yang sudah terpasang.

**Yang didapat**
- Jawaban atau kode berdasarkan panduan terbaru.
- Catatan nama pustaka dan versi yang dirujuk.
- Keterangan sumber: Context7, panduan resmi, atau pengetahuan umum.

## Tips dan batasan
- Hanya pustaka yang terdaftar di Context7 yang bisa dicari. Isinya disumbang komunitas, jadi akurasinya tidak dijamin. Untuk versi yang sangat baru, tetap periksa ulang.
- Setiap pertanyaan dibatasi sekitar tiga kali pencarian. Pertanyaan besar sebaiknya dipecah jadi pertanyaan kecil.
- Jangan memakai skill ini untuk pertanyaan umum tentang cara menulis kode yang tidak bergantung pada pustaka tertentu.
- Bila Context7 tidak tersedia, asisten memakai panduan resmi atau pengetahuan umum. Bagian dari pengetahuan umum diberi label jelas.
