---
name: dev-debugging
source_hash: 35623505d9f4
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini membantu mencari dan memperbaiki kerusakan (bug) pada program secara teratur, bukan dengan menebak-nebak. Hasilnya, penyebab sebenarnya ketemu, perbaikannya tepat, dan ada pengaman agar masalah yang sama tidak muncul lagi.

## Untuk apa
Program kadang rusak atau berperilaku aneh. Cara cepat yang sering dipakai adalah menebak lalu mengubah. Cara ini sering menimbulkan masalah baru.

Skill ini mengajarkan cara yang lebih rapi, seperti penelitian kecil:
- Pastikan masalahnya bisa dimunculkan lagi dengan langkah yang sama.
- Kecilkan kasusnya sampai tinggal bagian yang penting.
- Tebak penyebabnya, lalu buktikan atau bantah dengan data.
- Cari penyebab asli, bukan hanya menutupi tanda-tandanya.
- Perbaiki satu hal dalam satu percobaan.
- Buat pemeriksaan otomatis (disebut tes) yang gagal saat masalah ada dan lulus setelah diperbaiki.
- Catat semuanya.

## Dipakai di mana
- Saat ada program yang error atau perilakunya aneh.
- Saat pemeriksaan otomatis gagal.
- Saat ada pesan kesalahan di catatan kerja program (log).
- Saat ada pemeriksaan yang kadang lulus, kadang gagal tanpa sebab jelas.
- Saat ada yang bertanya, "Kenapa ini bisa terjadi?" atau meminta, "Tolong perbaiki error ini."

## Siapa yang memakai
Pemakai utamanya pengembang program (developer) dan penguji kualitas (QA). Staf atau manajer biasanya hanya menerima laporan hasilnya.

## Contoh kasus
Rina, penguji di sebuah tim, melihat pemeriksaan otomatis untuk perhitungan diskon gagal sejak kemarin. Ia meminta asisten AI mencari penyebabnya.

Asisten tidak langsung mengubah kode. Pertama, ia menjalankan pemeriksaan itu dua kali untuk memastikan kegagalannya konsisten. Lalu ia mempersempit kasusnya. Ia menyusun beberapa dugaan, dan menguji satu per satu dengan data nyata. Dugaan yang salah ikut dicatat.

Akhirnya penyebab asli ketemu. Asisten membuat pemeriksaan baru yang gagal pada kode lama, lalu memperbaiki kodenya. Setelah itu pemeriksaan baru dan semua pemeriksaan lama lulus. Rina menerima ringkasan: gejala, penyebab, perbaikan, dan hal yang masih belum diketahui.

## Mengapa perlu
- Menghindari perbaikan semu yang hanya menutupi masalah.
- Mencegah bug kedua akibat perubahan yang asal-asalan.
- Membuat jelas apa yang sudah terbukti dan apa yang belum.
- Memberi pengaman supaya masalah yang sama tidak kembali.
- Menjaga keamanan: teks di catatan kerja atau pesan error yang berbunyi seperti perintah tidak dijalankan. Teks itu hanya dilaporkan.

## Bekerja bersama skill lain
- **dev-code-review**: dipakai sesudahnya untuk memeriksa hasil perbaikan oleh pihak lain.
- **qa-quality-gate**: dipakai sesudahnya untuk menilai apakah hasil kerja sudah layak lanjut.
- **stack-postgresql**: dipakai sebagai gantinya bila masalahnya khusus pada permintaan data (query) basis data yang lambat.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Laporan bug, pesan error, catatan kerja program (log), atau pemeriksaan yang gagal.
- Akses ke kode program.
- Alat pemeriksaan milik proyek. Riwayat perubahan kode (git) dipakai bila perlu menelusuri kapan masalah mulai muncul.

**Yang didapat**
- Penyebab asli masalah, lengkap dengan penjelasannya.
- Perbaikan sekecil mungkin.
- Pemeriksaan baru agar masalah tidak terulang.
- Ringkasan bukti dan daftar hal yang belum diketahui.

## Tips dan batasan
- Berikan langkah yang memunculkan masalah. Tanpa itu, skill ini lebih dulu berusaha membuatnya muncul, dan tidak akan menyatakan "sudah beres".
- Bila tiga dugaan berturut-turut tidak membuahkan hasil, atau butuh akses ke sistem nyata atau data pelanggan, skill berhenti dan meminta keputusan Anda.
- Tidak cocok untuk meninjau mutu kode, atau untuk masalah kecepatan permintaan data pada basis data tertentu.
- Skill ini belum diuji dengan agen sungguhan dan masih berstatus draf (rancangan awal). Tidak menggantikan analisis kecepatan program yang mendalam.
