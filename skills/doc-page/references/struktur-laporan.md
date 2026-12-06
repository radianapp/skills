# Struktur laporan analisis halaman

Gunakan `##` untuk bab dan `###` untuk sub bab supaya sidebar daftar isi terbentuk. Urutan bab di bawah dijaga agar pembaca non-teknis mendapat jawaban lebih dulu, rincian sesudahnya.

## Header (tabel kecil di bawah judul)
URL dan nama route · berkas yang dianalisis · tanggal · **status verifikasi** (dari kode saja, atau juga diuji di browser dan tes) · story atau ADR acuan bila ada.

## Bab wajib, berurutan

1. **Ringkasan**: jawaban langsung atas pertanyaan user (mis. "kenapa wajib?"), lalu 3 sampai 6 temuan utama bernomor. Satu kalimat per temuan.
2. **Tujuan halaman**: untuk apa halaman ada, masalah apa yang diselesaikan, dan data yang dihasilkan dipakai siapa/di mana.
3. **Siapa yang memakai dan siapa yang boleh**: tabel peran × (buka halaman, lihat hasil). Sebut aturan di kode, apa yang dilihat peran yang ditolak, dan syarat tambahan (login, tenant aktif, status akun).
4. **Penjelasan tiap bidang**: tabel dengan kolom *Bidang, Wajib?, Isi yang valid, Contoh, Dipakai untuk*. Tulis batas panjang, pilihan, bawaan, dan efek nilai kosong. Tambahkan daftar bidang yang ada di model tetapi tidak ada di form.
5. **Alur kerja**: diagram `mermaid flowchart` (login, izin, validasi, simpan, redirect) dilengkapi penjelasan langkah bernomor. Sertakan jalur gagal dan kode statusnya.
6. **Yang disimpan dan ke mana**: tabel *Tujuan, Data, Catatan* (tabel basis data, log audit, berkas, antrean, email). Tulis tegas bila sesuatu tidak ikut tersimpan atau tidak ada efek samping. Tambahkan sub bab "Apa yang terjadi kemudian pada data ini" bila ada pemakai data di proses lain.
7. **Validasi**: tabel per lapisan (browser, form, layanan, basis data) berisi aturan dan pesan. Lalu sub bab **Yang tidak divalidasi (celah)**.
8. **Masalah kegunaan bagi pengguna non-teknis**: tabel *#, Masalah, Dampak*.
9. **Rekomendasi**: usulan bernomor, diurutkan dari dampak terbesar. Tandai bahwa keputusan ada pada peninjau.
10. **Pertanyaan terbuka**: semua yang belum ditelusuri atau diuji. Bagian ini tidak boleh kosong secara otomatis. Bila memang kosong, tulis apa yang sudah diverifikasi.
11. **Bukti (kutipan kode)**: daftar poin berformat `klaim: kutipan pendek di berkas:baris`. Setiap klaim penting di bab sebelumnya harus punya kutipan di sini.

## Gaya
- Fakta dan dugaan dipisah. Dugaan diberi kata "kemungkinan" atau "hipotesis dari kode, belum diuji".
- Istilah teknis pertama kali muncul disertai arti singkat dalam bahasa awam.
- Hindari mengulang isi kode. Jelaskan efeknya bagi pengguna.
- Tabel lebih baik daripada paragraf panjang untuk bidang, peran, dan validasi.
