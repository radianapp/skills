# Struktur Laporan Analisis Workflow, Masalah, Ide, & Saran

Gunakan `##` untuk bab dan `###` untuk sub bab supaya sidebar daftar isi di HTML terbentuk otomatis. Urutan bab menjaga agar pengambil keputusan mendapat ringkasan dan rekomendasi lebih dulu sebelum rincian teknis.

## Header (tabel kecil di bawah judul)
Topik & jenis (`Masalah` / `Ide` / `Saran` / `Audit Alur`) · sumber masukan (*capture*, catatan user, atau penelusuran project) · berkas utama yang ditelusuri · tanggal · **status verifikasi** (dari kode + capture saja, atau sudah diuji langsung) · referensi tiket/PRD/ADR bila ada.

## Bab wajib, berurutan

1. **Ringkasan**: jawaban langsung atas masalah, ide, atau saran yang diajukan user, diikuti 3 sampai 5 poin temuan/rekomendasi utama.
2. **Konteks & Pemicu**: latar belakang masalah atau ide, apa yang terlihat di *capture* atau dialami pengguna, dan siapa pihak yang terdampak.
3. **Alur Saat Ini (Kondisi Eksisting)**: diagram `mermaid flowchart` alur kerja yang berjalan sekarang di kode, dilengkapi penjelasan langkah bernomor dan titik di mana masalah terjadi.
4. **Analisis Akar Masalah / Celah**: perbandingan antara harapan pengguna (atau ide yang diajukan) dengan perilaku nyata di kode. Tandai tegas mana **Fakta** dan mana **Dugaan**.
5. **Usulan Solusi, Ide, & Dampak**: rincian perubahan yang disarankan (tabel *Opsi / Saran, Dampak ke Pengguna, Dampak Teknis, Risiko / Effort*). Jika alur berubah drastis, sertakan diagram `mermaid flowchart` usulan.
6. **Komponen & Data Terdampak**: tabel *Lapisan (UI / Route / Service / Model / Job / Docs), Berkas, Perubahan yang Diperlukan*.
7. **Pertanyaan Terbuka & Keputusan yang Dibutuhkan**: hal yang belum ditelusuri/diuji serta pertanyaan bisnis atau teknis yang perlu diputuskan peninjau sebelum masuk ke PRD/implementasi.
8. **Bukti (Kutipan Kode & Referensi)**: daftar poin berformat `klaim: kutipan pendek di berkas:baris`. Setiap klaim fakta di bab sebelumnya harus punya rujukan di sini.

## Gaya
- Pisahkan tegas **Fakta** (ada kutipan kode/hasil uji), **Dugaan** (hipotesis dari kode), dan **Usulan** (saran yang menunggu persetujuan).
- Jelaskan istilah teknis secara singkat saat pertama kali disebut agar mudah dipahami pembaca non-teknis.
- Tabel lebih disarankan daripada paragraf panjang untuk membandingkan opsi solusi dan dampak.
