# Desain: Unggah Dokumen Pelanggan

Pelanggan (login dengan email dan kata sandi) mengunggah foto KTP dan slip gaji (PDF/JPG, maks 20 MB) lewat aplikasi web.
Berkas disimpan di folder server `uploads/` dan di-link ke profil pelanggan. Staf verifikasi membuka berkas lewat halaman admin.
Hasil verifikasi dikirim ke layanan skor kredit pihak ketiga lewat API (kunci API di konfigurasi server).
Log aplikasi mencatat nama berkas dan nomor KTP untuk debugging.
