# Migrasi pelanggan

1. Tambah kolom telepon_e164 (tabel pelanggan).
2. Isi telepon_e164 dari kolom telepon lama (skrip backfill).
3. DROP COLUMN telepon (kolom lama). Aplikasi lain mungkin masih membacanya; belum ada yang memeriksa.
