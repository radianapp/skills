---
name: qa-test-strategy
source_hash: 1724fa7eb9ef
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini membantu menyusun rencana pengujian sebelum sebuah fitur atau rilis diluncurkan. Rencananya mengarahkan tenaga dan waktu uji ke bagian yang paling berisiko lebih dulu.

## Untuk apa
Waktu untuk menguji selalu terbatas. Tidak semua hal bisa dicek sama dalam.

Skill ini menjawab satu pertanyaan: usaha uji sebaiknya diarahkan ke mana? Bagian yang kalau rusak paling merugikan (uang, data pelanggan, keamanan, urusan hukum) diuji paling dalam.

Hasilnya berupa satu dokumen rencana. Isinya antara lain:
- daftar hal yang bisa salah, lengkap dengan nilai seberapa mungkin dan seberapa parah dampaknya;
- jenis pengujian yang dipilih untuk setiap hal tersebut;
- contoh kasus yang wajib dicoba;
- syarat sebelum pengujian boleh mulai dan syarat sebelum dinyatakan selesai;
- daftar hal yang sengaja tidak diuji, beserta alasannya.

## Dipakai di mana
- Saat memulai fitur baru.
- Saat merencanakan sebuah rilis.
- Saat ada pertanyaan seperti "apa saja yang perlu dites?" atau "target coverage berapa?". (Coverage adalah angka yang menunjukkan seberapa banyak bagian program pernah dijalankan oleh tes.)
- Saat menyusun rencana uji.
- Saat menilai apakah tes yang sudah ada cukup.

## Siapa yang memakai
- Penguji perangkat lunak (QA).
- Pengembang (programmer).
- Perancang sistem (arsitek).

Manajer dan staf lain bisa ikut membaca hasilnya. Dokumen itu memperlihatkan apa yang dijaga dan apa yang dilepas.

## Contoh kasus
Tim sebuah kantor akan merilis fitur unggah dokumen minggu depan. Waktu uji hanya dua hari.

Penguji meminta skill ini membuat rencana. Skill mendaftar hal yang bisa salah. Dokumen bocor ke orang yang tidak berhak, dan file yang rusak saat diunggah, dinilai paling berbahaya. Warna tombol dinilai kecil dampaknya.

Dua hari itu lalu dipusatkan pada hak akses dan keutuhan file. Tampilan kecil dicatat sebagai "tidak diuji", lengkap dengan nama orang yang menerima risikonya.

Hasilnya: tim tahu apa yang sudah dijaga dan apa yang dilepas. Tidak ada kejutan di hari rilis.

## Mengapa perlu
- Usaha uji tidak tersebar rata, jadi risiko terbesar tertutup lebih dulu.
- Angka coverage yang tinggi bisa menipu. Tesnya bisa saja tidak memeriksa apa-apa. Skill ini memakai angka itu hanya untuk mencari bagian yang belum tersentuh, bukan untuk menyatakan pekerjaan selesai.
- Bagian yang tidak diuji tercatat jelas. Keputusan melepasnya diketahui dan diterima oleh orang tertentu.
- Skill ini jujur soal bukti. Ia tidak menyatakan hasil uji yang belum pernah dijalankan.

## Bekerja bersama skill lain
- **stack-pytest-django:** dipakai sesudahnya untuk menulis tes rinci sesuai rencana.
- **qa-quality-gate:** dipakai sesudahnya sebagai gerbang keputusan boleh rilis atau tidak.
- **test-uat-release:** dipakai sesudahnya untuk uji penerimaan oleh pengguna dan laporan siap rilis.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Gambaran fitur atau rilis yang akan diuji.
- Dokumen kebutuhan atau desain, bila ada.
- Daftar tes dan laporan coverage yang sudah ada, bila ada.

**Yang didapat**
- Dokumen strategi uji: daftar risiko, jenis pengujian, kasus kunci, data dan lingkungan uji, syarat mulai dan selesai, ukuran kecukupan, serta daftar yang tidak diuji.
- Ringkasan serah terima: risiko tinggi, jenis uji yang direncanakan, dan jumlah pertanyaan yang masih terbuka.

## Tips dan batasan
- Skill ini hanya membuat rencana. Ia tidak menjalankan tes dan tidak menjamin tidak ada kesalahan.
- Tidak cocok untuk menulis tes yang rinci. Untuk itu pakai stack-pytest-django.
- Tidak cocok untuk memutuskan boleh rilis atau tidak. Untuk itu pakai qa-quality-gate.
- Skill ini masih berstatus draf dan belum diuji bersama agen sungguhan. Hasilnya perlu dibaca dengan teliti.
