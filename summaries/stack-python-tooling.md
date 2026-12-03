---
name: stack-python-tooling
source_hash: 48f82d6fc6c8
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini mengatur cara menyiapkan dan merawat proyek Python agar hasilnya sama di laptop siapa pun dan di server. Ia juga memastikan paket tambahan diperiksa dulu sebelum dipasang.

## Untuk apa
Proyek Python memakai banyak paket buatan pihak lain. Bila cara pasangnya tidak seragam, program bisa jalan di satu komputer tetapi gagal di komputer lain. Skill ini menetapkan standar yang rapi:

- Setiap proyek punya "ruang kerja" sendiri, terpisah dari komputer. Paket tidak dipasang ke sistem utama.
- Versi semua paket dicatat dan dikunci, sehingga semua orang memakai versi yang sama.
- Satu berkas pusat menyimpan semua pengaturan.
- Pemeriksa gaya penulisan kode dan pengujian otomatis ikut disiapkan.
- Paket baru dicek dulu sebelum dipasang. Paket dengan nama mirip paket populer (bisa jadi salah ketik atau tiruan berbahaya), baru dibuat, atau tanpa sumber jelas ditandai. Agen lalu bertanya ke pemilik proyek.
- Paket yang sudah terpasang dicek apakah punya celah keamanan yang diketahui.

## Dipakai di mana
- Saat memulai proyek Python baru.
- Saat daftar paket proyek lama berantakan dan tidak ada versinya.
- Saat menambah pemeriksa kode otomatis.
- Saat ada keluhan "di komputer saya jalan, di komputer lain tidak".
- Saat akan menambah paket baru.

## Siapa yang memakai
Pemakai utamanya pengembang (developer) dan tim operasional server (devops). Staf non-teknis tidak menjalankannya langsung. Mereka cukup tahu bahwa proyek yang memakainya lebih tertib dan lebih aman.

## Contoh kasus
Sebuah tim punya aplikasi Python. Daftar paketnya tanpa nomor versi. Rina, pengembang baru, memasangnya di laptop dan program error. Padahal di laptop Budi baik-baik saja.

Rina meminta agen memakai skill ini. Agen mencatat dulu cara kerja proyek saat ini. Lalu agen membuat ruang kerja khusus proyek dan mengunci semua versi paket. Pengaturan pemeriksa kode dan pengujian dikumpulkan di satu berkas.

Saat agen hendak menambah satu paket yang namanya mirip paket terkenal, agen berhenti dan bertanya ke Rina. Paket itu ternyata salah ketik, lalu diganti yang benar.

Terakhir, agen mencoba memasang semuanya dari nol di ruang kerja baru, menjalankan pengujian, dan melaporkan hasilnya. Sekarang Rina dan Budi mendapat hasil yang sama.

## Mengapa perlu
- Hasil sama di mana pun, jadi waktu tidak terbuang mencari penyebab beda hasil.
- Paket asing berjalan dengan hak yang sama seperti aplikasi. Karena itu menambahnya adalah keputusan, bukan kebiasaan sambil lalu.
- Pemeriksaan sejak awal mengurangi risiko paket tiruan atau paket yang punya celah keamanan.
- Perintah standar yang tercatat membuat manusia dan agen AI bekerja dengan cara yang sama.

## Bekerja bersama skill lain
- **stack-django:** membahas hal khusus Django. Skill ini hanya mengurus tooling umum Python.
- **ops-ci-cd:** dipakai berikutnya untuk menjalankan pemeriksaan ini otomatis di jalur pengiriman (pipeline). Skill ini tidak membahas pipeline itu.
- **stack-pytest-django:** dipakai berikutnya untuk pengujian pada proyek Django.
- **dev-code-review:** dipakai berikutnya untuk peninjauan kode.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Folder proyek Python.
- Daftar paket atau berkas pengaturan yang sudah ada, bila ada.
- Kebutuhan tim, misalnya alat apa yang disukai.
- Versi Python yang dipakai.

**Yang didapat**
- Berkas pengaturan pusat proyek.
- Berkas daftar paket yang terkunci versinya.
- Pengaturan pemeriksa gaya kode dan pengujian.
- Pemeriksaan otomatis sebelum kode disimpan.
- Perintah standar untuk pasang, periksa, uji, dan audit.
- Laporan paket yang ditandai, serta perintah yang sudah dan belum terverifikasi.

## Tips dan batasan
- Skill ini belum diuji dengan agen sungguhan. Statusnya masih draft.
- Nomor versi alat di contoh perlu dicek lagi terhadap rilis terbaru.
- Tidak cocok untuk membahas cara menerbitkan paket ke toko paket Python (PyPI) secara rinci.
- Tidak cocok untuk urusan khusus Django atau jalur pengiriman otomatis. Pakai skill lain untuk itu.
- Bila alat atau internet tidak tersedia, hasilnya dilaporkan "belum diverifikasi", bukan dianggap berhasil.
