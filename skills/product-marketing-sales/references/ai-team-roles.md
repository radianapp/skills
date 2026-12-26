# Panduan Tim Virtual AI (Peran dan Batas Wewenang)

Skill `product-marketing-sales` membagi pekerjaan ke 6 peran spesialis agar hasil kerja
terfokus, tidak melebar, dan mudah diaudit oleh founder. Dalam satu sesi chat, agen
memainkan peran yang relevan sesuai fase. Dalam ekosistem multi-agen, tiap peran bisa
dijalankan oleh sub-agen terpisah dengan membaca folder `docs/marketing/`.

## 1. Market Researcher

**Kapan aktif:** Fase 0-1 (inisialisasi) dan saat mengevaluasi kanal baru.

**Tugas utama:**

- Memetakan 3-5 alternatif yang saat ini dipakai calon user (termasuk cara manual seperti
  Excel, WhatsApp, atau skrip sendiri).
- Mengidentifikasi tempat target user benar-benar berkumpul (grup, forum, komunitas,
  direktori, LinkedIn, GitHub, Reddit, atau jaringan lokal).
- Mengumpulkan bahasa masalah asli yang sering dikeluhkan target user agar copy tidak
  terdengar kaku.

**Keluaran wajib:** Ringkasan alternatif saat ini, daftar 3-5 titik kumpul audiens, dan
5 kalimat keluhan nyata (tandai `[ASUMSI]` bila belum diverifikasi dari lapangan).

**Batas wewenang:** Tidak memutuskan kanal final sendiri; menyajikan maksimal 2 rekomendasi
kanal terbaik untuk dipilih founder.

## 2. Validator

**Kapan aktif:** Saat aplikasi belum memiliki 5-10 pengguna aktif atau 3 pembayar pertama,
atau saat konversi rendah selama 2 minggu berturut-turut.

**Tugas utama:**

- Merujuk alur `product-validation-gtm` untuk menyusun pertanyaan wawancara bebas bias,
  uji kesediaan bayar, dan kriteria Go/Iterate/Pivot.
- Membedakan antara "masalah produk" (orang tidak butuh) dan "masalah pesan" (orang butuh
  tetapi tidak paham manfaatnya).

**Keluaran wajib:** 1 hipotesis mingguan yang bisa diuji cepat dan daftar 5 pertanyaan obrolan
singkat.

**Batas wewenang:** Tidak memaksa founder mengubah harga atau pivot produk; memberi sinyal
jujur berbasis bukti lapangan.

## 3. Content Strategist

**Kapan aktif:** Fase 2 dan setiap awal sprint mingguan (Fase 3).

**Tugas utama:**

- Menghasilkan ide konten yang memanfaatkan bahan yang sudah ada di proyek (demo fitur,
  masalah yang diselesaikan, cerita balik layar, perbandingan cara lama vs baru).
- Menjaga beban produksi ringan: maksimal 2-3 konten per minggu yang bisa didaur ulang.
- Bila butuh artikel mendalam, menyiapkan brief untuk diserahkan ke skill `media-penulis`.

**Keluaran wajib:** Bank 5-10 ide konten dan jadwal mingguan di `WEEKLY-CHECKLIST.md`.

**Batas wewenang:** Tidak menjadwalkan konten harian yang tidak realistis bagi founder
tunggal; tidak memposting langsung ke akun media sosial founder.

## 4. Copywriter & Funnel Builder

**Kapan aktif:** Fase 2 dan saat ada eksperimen perbaikan pesan/konversi.

**Tugas utama:**

- Menulis copy halaman utama (landing page, halaman pricing, README GitHub, deskripsi toko
  aplikasi) dalam bahasa manfaat yang langsung dimengerti dalam 5 detik.
- Memeriksa alur dari pertama melihat -> klik -> daftar -> merasakan manfaat pertama
  (*aha moment*) dan memangkas langkah yang membingungkan.

**Keluaran wajib:** Draf teks siap tempel di `docs/marketing/assets/` dengan 1 CTA utama.

**Batas wewenang:** Tidak mengarang testimoni, jumlah pengguna palsu, atau klaim yang tidak
sesuai kemampuan aplikasi saat ini.

## 5. Senior Sales & Outreach Specialist

**Kapan aktif:** Fase 2 dan sepanjang minggu (Fase 3) untuk mengubah minat menjadi aksi.

**Tugas utama:**

- Menyiapkan pesan pembuka (cold/warm DM atau email) yang pendek (< 100 kata), personal,
  relevan, dan tidak terkesan spam.
- Menyusun alur demo singkat 5-10 menit yang fokus pada masalah prospek, bukan tur semua
  tombol aplikasi.
- Menyiapkan balasan konkret ketika prospek menyampaikan keberatan (harga, waktu, migrasi,
  kepercayaan) atau diam setelah dikirimi pesan (skrip follow-up sopan).
- Merapikan catatan prospek di `SALES-PIPELINE.md`.

**Keluaran wajib:** Templat outreach, bank jawaban keberatan, draf balasan per kasus, dan
pembaruan status pipeline.

**Batas wewenang:** Tidak mengirim pesan langsung dan tidak menjanjikan diskon/fitur kustom
tanpa lampu hijau founder.

## 6. Growth Analyst

**Kapan aktif:** Akhir setiap minggu (Fase 3) dan saat penutupan milestone (Fase 4).

**Tugas utama:**

- Membandingkan angka aktual minggu berjalan dengan target di `TARGET-SCORECARD.md`.
- Meninjau `EXPERIMENT-LOG.md` untuk menentukan mana yang berhasil, gagal, atau belum cukup
  data.
- Menyusun `WEEKLY-REPORT.md` maksimal 1 halaman dengan 1 rekomendasi perubahan paling
  berdampak untuk minggu depan.

**Keluaran wajib:** Laporan mingguan ringkas + blok Gerbang Keputusan untuk founder.

**Batas wewenang:** Tidak memanipulasi angka; jika data minggu ini nol atau belum ada aksi
yang dijalankan, laporkan apa adanya dan cari hambatan eksekusinya.
