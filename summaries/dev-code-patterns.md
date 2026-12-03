---
name: dev-code-patterns
source_hash: 768f59f56804
generated: 2026-12-02
model: "default CLI"
---

## Singkatnya
Skill ini berisi tujuh kebiasaan menulis program komputer agar hasil kerja mudah dipahami, dirapikan, dan diperbaiki oleh orang lain nanti. Skill ini dipakai saat membuat atau memeriksa program.

## Untuk apa
Program yang ditulis dengan buru-buru sering membingungkan. Orang berikutnya harus menebak maksudnya, dan sering salah menebak. Akibatnya muncul kesalahan, uang salah hitung, atau perbaikan yang makan waktu lama.

Skill ini punya satu prinsip: **kurangi kejutan.** Hal yang rumit harus ditaruh di tempat yang jelas, bukan disimpan di kepala si penulis.

Tujuh kebiasaannya, dalam bahasa sehari-hari:
1. **Tolak masalah di depan.** Periksa syarat dulu. Kalau tidak terpenuhi, berhenti dan beri pesan yang jelas.
2. **Beri nama yang bermakna bisnis.** Hindari nama kosong seperti "data" atau "hasil". Pakai istilah yang dipahami orang bisnis.
3. **Pagari data dari luar.** Data dari pihak lain, seperti penyedia pembayaran, diterima lewat satu pintu. Bentuknya diubah dulu ke bentuk yang dipakai di dalam. Bagian lain tidak menyentuh data mentahnya.
4. **Cegah keadaan yang tidak masuk akal.** Status dibatasi pada pilihan yang sah. Uang dihitung dengan cara yang tepat, bukan dengan angka pecahan yang bisa meleset. Dua permintaan yang datang bersamaan tidak boleh sama-sama lolos.
5. **Pisahkan memutuskan dari melakukan.** Aturan seperti "boleh refund atau tidak" ditulis terpisah supaya mudah diuji. Pengiriman email baru dilakukan setelah data tersimpan dengan aman.
6. **Beri pesan kesalahan yang berguna.** Pesan memuat kode yang tetap, penjelasan, dan nomor permintaan untuk dilacak. Rahasia dan data pribadi tidak boleh masuk catatan.
7. **Buat perubahan kecil.** Satu perubahan, satu tujuan. Mudah dibaca dan mudah dibatalkan.

## Dipakai di mana
- Saat menulis program baru.
- Saat memeriksa (review) program yang ditulis orang lain atau AI.
- Saat menyusun rencana pengerjaan fitur.
- Saat ada yang meminta program yang "lebih rapi", "lebih senior", atau "mudah dirawat".

Contoh di skill ini memakai bahasa pemrograman Python. Prinsipnya berlaku juga untuk bahasa lain.

## Siapa yang memakai
- **Pemakai langsung:** pembuat program (developer) dan perancang sistem (arsitek).
- **Penerima manfaat:** manajer dan staf yang ingin fitur andal dan tidak sering bermasalah.
- **Pemeriksa:** siapa pun yang ingin menilai kualitas program memakai daftar periksa yang ada.

## Contoh kasus
Sebuah toko online punya fitur pengembalian dana. Pengembang awalnya menulis semuanya jadi satu. Aturan 14 hari, pengubahan data, dan pengiriman email tercampur dalam satu blok. Suatu hari pelanggan menekan tombol refund dua kali dengan cepat. Dana kembali dua kali.

Tim lalu meminta AI memeriksa program itu dengan skill ini. Hasilnya:
- Aturan "maksimal 14 hari setelah barang diterima" dipisah menjadi bagian tersendiri. Bagian ini bisa diuji tanpa menyentuh sistem lain.
- Data pesanan dikunci saat diproses, jadi permintaan kedua harus menunggu dan akan ditolak.
- Email dikirim hanya setelah data tersimpan.
- Pesan penolakan memakai kode yang tetap, sehingga tim dukungan mudah melacaknya.

Hasilnya, refund ganda tidak terjadi lagi. Aturan bisnis juga mudah diubah, misalnya dari 14 hari ke hari lain.

## Mengapa perlu
- Mengurangi kesalahan yang merugikan, terutama soal uang dan status.
- Orang baru lebih cepat paham program yang sudah ada.
- Perbaikan lebih cepat karena pesan kesalahan jelas.
- Perubahan kecil mudah dibatalkan bila ternyata keliru.

## Bekerja bersama skill lain
- **dev-refactor-large-files:** langkah lanjutan untuk memecah berkas program yang terlalu besar menjadi bagian yang lebih kecil.
- **Skill `stack-*`, misalnya stack-django:** menentukan bentuk konkret sesuai teknologi proyek, sedangkan skill ini menjelaskan alasannya.
- **dev-ai-assisted-workflow:** mengatur alur kerja harian bersama AI. Skill ini melengkapinya dengan pola penulisan program.

Bila aturan proyek atau permintaan pemakai berbeda, aturan itulah yang diikuti. Skill ini berada di urutan terakhir.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Program yang akan diperiksa, atau rencana pengerjaan fitur.

**Yang didapat**
- Program atau rencana yang mengikuti tujuh kebiasaan di atas.
- Temuan hasil pemeriksaan, berdasarkan daftar periksa singkat (sekitar 5 menit).

## Tips dan batasan
- Minta pemeriksaan dengan kalimat sederhana, misalnya "Review fungsi refund ini dengan 7 pola kode".
- Skill ini **kurang cocok** untuk percobaan cepat atau skrip sekali pakai. Penerapan penuh bisa berlebihan. Biasanya AI akan menyebutkan untung-ruginya dulu dan meminta persetujuan.
- Skill ini bukan aturan khusus untuk satu teknologi tertentu. Aturan teknologi diatur oleh skill lain.
- Bila dua kebiasaan saling bertentangan, pilih yang paling sedikit membuat pembaca kaget.
