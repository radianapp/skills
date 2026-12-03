---
name: qa-quality-gate
source_hash: ff99acbb986b
generated: 2026-12-02
model: "default CLI"
---

## Singkatnya
Skill ini adalah "pemeriksa kelayakan". Ia memastikan sebuah pekerjaan memang siap dimulai, benar-benar selesai, atau siap dirilis. Ia menilai dengan bukti, bukan dengan perasaan.

## Untuk apa
Pekerjaan sering dibilang "sudah beres", padahal belum dicek. Skill ini mencegah hal itu.

Ia punya dua pemeriksaan utama:
- **Sudah boleh mulai?** Cek apakah bahan awal sudah lengkap. Contohnya dokumen kebutuhan sudah disetujui, kriteria berhasil sudah jelas, dan pertanyaan yang menghambat sudah terjawab.
- **Sudah boleh dinyatakan selesai?** Cek apakah hasil kerja terbukti berjalan. Contohnya pengujian lulus, dokumentasi ada, tidak ada kata sandi yang bocor di kode, dan catatan perubahan sudah diperbarui.

Setiap butir pemeriksaan diberi satu dari empat status:
- **Lulus**: ada bukti yang bisa dicek ulang.
- **Gagal**: sudah dicek dan tidak memenuhi syarat.
- **Tidak diverifikasi**: tidak bisa dicek saat ini. Butir ini tidak dihitung lulus.
- **N/A**: tidak berlaku, disertai alasan singkat.

## Dipakai di mana
- Sebelum tim mulai mengerjakan sebuah kebutuhan fitur.
- Sebelum sebuah fitur dinyatakan selesai.
- Sebelum rilis, atau berkala per periode kerja.
- Saat ada yang bertanya "sudah boleh mulai?", "sudah selesai?", atau "siap rilis?".

## Siapa yang memakai
- Pengembang (developer).
- Penguji mutu (QA).
- Manajer produk.
- Agen AI pemimpin yang mengatur pekerjaan.

Manajer dan staf non-teknis cukup membaca laporannya. Laporan itu menjelaskan apa yang lulus, apa yang gagal, dan apa yang harus dibenahi.

## Contoh kasus
Sari adalah manajer produk. Timnya baru membuat fitur "unduh laporan dalam format CSV". Pengembang bilang fitur itu sudah selesai.

Sari meminta skill ini mengecek apakah fitur itu benar-benar selesai. Skill memeriksa tiap butir dan mencatat buktinya. Hasilnya, pengujian otomatis lulus. Tetapi dokumentasi fitur belum dibuat. Satu kriteria, yaitu pesan penolakan bagi pengguna tanpa izin, tidak punya pengujian sama sekali. Pemeriksaan kode otomatis tidak bisa dijalankan di lingkungan itu, jadi ditandai "Tidak diverifikasi".

Keputusannya: BELUM LULUS. Laporan menyebut apa yang harus dibenahi. Tim melengkapi dokumentasi dan pengujian yang kurang, lalu fitur diperiksa ulang.

## Mengapa perlu
- Mencegah fitur setengah jadi sampai ke pengguna.
- Semua orang melihat standar yang sama dan bisa memeriksa ulang buktinya.
- Butir yang tidak bisa dicek tidak diam-diam dianggap beres.
- Langkah yang boleh dilewati, misalnya untuk perbaikan darurat kecil, dicatat dengan alasannya. Tidak ada yang dilewati diam-diam.

## Bekerja bersama skill lain
- **dev-ai-assisted-workflow**: menyediakan prinsip "selesai artinya terbukti". Pengujian dan pemeriksaan kode dijalankan dengan perintah milik proyek.
- **qa-uat-release**: menjalankan uji coba oleh pengguna sungguhan, yang menjadi salah satu syarat "selesai".
- **ops-release**: menyiapkan nomor versi dan catatan perubahan, langkah setelah gerbang lulus.
- **doc-module, doc-api, arch-adr**: menyediakan dokumentasi dan catatan keputusan yang dicek keberadaannya.
- **tool-rakit** dan **tool-rakit-verify**: dipakai sebagai pengganti untuk proyek RAKIT, yang punya gerbang sendiri.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Dokumen kebutuhan produk dan cerita pengguna (user story).
- Kode dan hasil pengujian.
- Dokumentasi yang sudah ada.
- Perintah pengujian milik proyek.

**Yang didapat**
- Laporan lulus atau gagal untuk setiap butir, lengkap dengan buktinya.
- Tabel kriteria keberhasilan beserta buktinya, untuk pemeriksaan "selesai".
- Keputusan akhir dan daftar tindak lanjut.

## Tips dan batasan
- Skill ini hanya memeriksa. Ia tidak menjalankan uji coba pengguna dan tidak merilis apa pun.
- Skill ini tidak menetapkan angka standar sendiri, misalnya persentase minimal pengujian. Angka itu mengikuti aturan proyek.
- Tidak cocok untuk proyek RAKIT. Pakai gerbang bawaan RAKIT.
- Tanpa bukti, butir tidak akan diluluskan. Siapkan akses agar pemeriksaan bisa benar-benar dijalankan.
