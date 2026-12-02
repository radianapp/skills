# AI CLI atau SDK/API

## Pertanyaan penentu

1. **Siapa pemilik kredensial?** CLI memakai login satu orang di satu mesin. Server yang
   melayani banyak pengguna butuh key milik server (atau akun layanan) dan pencatatan
   pemakaian per pengguna.
2. **Berapa panggilan bersamaan?** Semua proses CLI di satu akun berbagi rate limit yang
   sama. Beberapa pengguna atau job paralel saling menghambat.
3. **Seberapa besar kontrol yang dibutuhkan?** Streaming token, tool kustom, pembatasan
   per tenant, dan retry terkontrol lebih mudah lewat SDK/API.
4. **Di mana kode berjalan?** CLI menjalankan agen dengan hak pengguna proses. Di server,
   itu berarti agen berjalan dengan hak server; isolasinya harus dibangun sendiri
   (kontainer, folder kerja terpisah, tanpa akses jaringan).
5. **Apakah ada manusia di loop?** Job terjadwal tanpa orang tidak bisa login ulang
   saat sesi kedaluwarsa.

## Ringkasan

| | AI CLI | SDK/API |
|---|---|---|
| Setup | Pasang CLI, login sekali | Key, library, kode klien |
| Biaya | Kuota/langganan akun pengguna atau tagihan API milik pengguna | Tagihan API milik server |
| Skala | Satu pengguna | Banyak pengguna |
| Isolasi | Hak pengguna lokal | Dibangun sendiri |
| Kontrol | Lewat flag | Penuh |
| Cocok untuk | Alat lokal, otomatisasi pribadi, prototipe | Layanan, SaaS, pipeline tanpa pengawasan |

## Jika memilih SDK/API

Ganti langkah 2 sampai 4 dengan: key dari secret manager (bukan di repo), klien dengan
timeout dan retry berbatas, antrean job, batas biaya per pengguna, dan log pemakaian. Langkah
5 sampai 7 (model dipatok, parse terstruktur, validasi, tinjauan manusia) tetap berlaku.
