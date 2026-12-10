# Daftar Stress-Test

Pakai sebagai bahan audit di langkah 2; pilih yang relevan, jangan membacakan semuanya.
Format temuan: **Temuan** → **Dampak** → **Saran** → **Berat** (Kritis / Tinggi / Sedang).

## Bisnis

- Siapa yang membayar, kenapa mau, dan berapa? Apakah pembayar sama dengan pengguna?
- Unit economics: biaya per pengguna aktif (infrastruktur, API/LLM, dukungan) vs pendapatan. Titik impas dalam rentang apa?
- Apa alternatif yang dipakai orang sekarang (termasuk "tidak melakukan apa-apa")? Kenapa pindah?
- Cara memperoleh pengguna pertama tanpa anggaran besar.
- Fokus: berapa produk yang sebenarnya sedang dirancang? Potong menjadi satu tesis inti.

## Legal dan kepatuhan

- Data pribadi: jenis, dasar pemrosesan, lokasi simpan, retensi, hak hapus.
- Konten pihak ketiga: scraping, hak cipta, syarat layanan sumber, takedown.
- Regulasi sektoral (keuangan, kesehatan, anak). Bila ada, itu syarat awal, bukan fase akhir.
- Kewajiban pembayaran dan pajak bila ada transaksi.

## Teknis

- Kapasitas 12 bulan: pengguna, data, request per detik, ukuran file. Hitung kasar dan tulis asumsinya.
- Bottleneck: storage, bandwidth, RAM, latensi, antrean, kuota dan biaya API/LLM.
- Titik tunggal kegagalan dan rencana pulih (backup yang pernah diuji pulih).
- Kompleksitas vs ukuran tim: apakah arsitektur bisa dirawat oleh orang yang ada? Monolit dulu kecuali ada alasan terukur.
- Tugas mana yang deterministik (kode biasa) dan mana yang benar-benar butuh AI? Pisahkan agar biaya dan perilaku terkendali.
- Keamanan: pemisahan ruang pengguna dan Admin Console, kontrol sensitif, rahasia.

## Eksekusi

- Jalur tercepat ke versi yang bisa diuji pengguna nyata (MVP) dan kriteria belajar darinya.
- Ketergantungan pada satu orang, satu vendor, atau satu sumber data.

## Verdict

Tutup dengan satu kata: **layak**, **layak-dengan-syarat** (sebutkan syaratnya), atau
**perlu-pivot** (sebutkan opsi). Verdict dan alasannya masuk Decision Log.
