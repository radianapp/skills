---
name: product-validation-gtm
description: 'Menyusun rencana validasi pasar, skrip wawancara pelanggan bebas bias (gaya Mom Test), struktur paket dan pricing berbasis nilai, copy halaman landing page yang tajam, serta strategi akuisisi 5-10 pelanggan berbayar pertama (B2B/SaaS) tanpa anggaran iklan besar. Pakai saat user ingin memvalidasi kesediaan bayar (willingness to pay), menyiapkan wawancara calon klien, menentukan tier harga, menulis copy landing page/pricing, menyusun pitch atau outreach B2B, atau merencanakan go-to-market tahap awal. Bukan untuk menyusun PRD/arsitektur teknis (pakai product-blueprint-architect atau product-prd) dan bukan untuk menulis artikel opini/blog panjang (pakai media-penulis).'
metadata:
  version: "1.0.0"
  status: active
  domain: product
  type: process
  phase: discover
  roles: "product-manager, product-owner, business-analyst, marketer"
  tags: "validation, gtm, pricing, landing-page, customer-discovery, b2b, outreach"
  inputs: "deskripsi produk/MVP; target pengguna dan pembeli; unit economics atau batasan biaya; status validasi saat ini"
  outputs: "ICP ringkas, skrip wawancara validasi, matriks pricing, kerangka copy landing page, rencana akuisisi 10 pelanggan pertama, dan kriteria go/pivot"
  requires: ""
  next: "product-blueprint-architect, product-prd, product-roadmap"
  dependencies: "tidak ada dependensi teknis; angka pasar dan biaya tanpa sumber selalu ditandai sebagai asumsi"
  limitations: "Tidak menggantikan percakapan nyata dengan calon pembeli; proyeksi konversi dan harga bersifat hipotesis awal sampai teruji di lapangan."
  example: "Bantu susun skrip wawancara validasi B2B, struktur pricing kredit, dan copy landing page untuk mendapatkan 10 klien pertama produk SaaS"
  last-reviewed: "2026-12-12"
---

# Product Validation & GTM

Panduan terstruktur untuk memvalidasi permintaan pasar, menguji kesediaan bayar, menyusun pricing dan copy landing page, serta mendapatkan 5-10 pelanggan berbayar pertama secara hemat sebelum menginvestasikan waktu membangun fitur skala besar atau payment gateway kompleks.

## Prinsip

- **Pujian bukan validasi, komitmen adalah validasi.** Kalimat "keren, nanti saya pakai" tidak dihitung. Bukti validasi adalah komitmen nyata: jadwal sesi onboarding, berbagi data uji, kesepakatan pilot, atau pembayaran awal.
- **Tanyakan kejadian nyata, bukan opini masa depan.** Hindari pertanyaan menjebak ("apakah kamu mau bayar untuk ini?"). Tanyakan bagaimana mereka menyelesaikan masalah itu dalam 30 hari terakhir, berapa waktu/biaya yang habis, dan alat apa yang sudah dicoba.
- **Mulai dari satu ICP sempit.** Jauh lebih mudah menutup 10 klien pertama dari satu segmen dengan masalah akut daripada menjual solusi umum ke "semua bisnis".
- **Harga diuji sejak awal.** Rancang paket berdasarkan nilai bisnis dan unit economics (agar margin aman), lalu uji angkanya langsung dalam percakapan sebelum membuat sistem billing otomatis.
- **Asumsi diberi label, tidak dikarang.** Angka pasar, rasio konversi, dan rentang harga tanpa data nyata ditulis sebagai asumsi dengan cara memverifikasinya.

## Kapan Digunakan

- Produk sudah punya konsep/blueprint atau MVP dan perlu menguji apakah target pasar benar-benar bersedia membayar.
- Perlu menyusun skrip wawancara calon pengguna/pembeli B2B (5-10 responden).
- Perlu merancang struktur paket harga (tier, batasan kuota, pendorong upgrade), copy halaman landing/pricing, atau pesan outreach/pitch singkat.

## Alur Kerja

### 1. Tajamkan ICP & Hipotesis Nilai

Tetapkan empat hal dalam satu halaman ringkas:

- **Ideal Customer Profile (ICP):** Segmen spesifik (jenis tim/perusahaan, ukuran, konteks kerja), bedakan **Pengguna Harian** dan **Pembeli (Buyer)** bila berbeda.
- **Masalah Akut & Alternatif Saat Ini:** Bagaimana mereka mengerjakannya hari ini (manual, spreadsheet, skrip sendiri, kompetitor, atau dibiarkan) dan biaya/risiko nyata dari cara lama itu.
- **Posisi & Pembeda Utama:** Satu kalimat jelas mengapa mereka memilih produk ini dibanding alternatif terdekat.
- **Bukti Komitmen yang Dikejar:** Definisikan bentuk komitmen target (mis. 3 klien pilot berbayar atau 5 tim aktif memakai data nyata dalam 14 hari).

### 2. Susun Skrip Wawancara Validasi (5-7 Pertanyaan)

Rancang panduan obrolan 15-20 menit yang fokus menggali fakta, bukan menjual terlalu cepat:

1. **Konteks kerja:** "Ceritakan alur terakhir kali tim kamu mengerjakan [tugas X]."
2. **Titik sakit nyata:** "Bagian mana yang paling sering gagal, lambat, atau bikin repot?"
3. **Biaya/dampak:** "Berapa jam kerja atau biaya alat yang keluar untuk itu tiap bulan?"
4. **Upaya sebelumnya:** "Alat atau cara apa yang sudah pernah dicoba, dan kenapa masih kurang pas?"
5. **Pengambilan keputusan (B2B):** "Kalau ada solusi yang memangkas masalah ini, siapa saja yang biasanya ikut menyetujui pembelian?"
6. **Uji solusi & harga:** Tunjukkan demo/prototipe singkat, lalu sebut rentang harga konkret dan amati reaksi ("Pada rentang Rp X/bulan, apakah ini masuk akal atau terlalu mahal untuk masalah tadi?").
7. **Tutup dengan komitmen:** Minta langkah konkret (uji dengan 1 kasus nyata minggu ini, daftar pilot berbayar, atau rujukan 1 kolega dengan masalah serupa).

### 3. Rancang Struktur Pricing & Paket

- Batasi maksimal **3 tier jelas** (mis. Starter, Growth, Custom/Enterprise) agar pembeli tidak bingung.
- Ikatkan batas paket pada **metrik nilai** yang selaras dengan biaya operasional (mis. kredit berbobot, jumlah proyek/seat, retensi data, atau fitur isolasi/private worker), bukan harga flat yang berisiko merugi saat pemakaian melonjak.
- Pastikan perbedaan antar tier langsung terbaca dalam 10 detik dan punya jalur upgrade alami.
- Untuk 5-10 klien pertama, prioritaskan **pilot/invoice manual** dulu sebelum membangun integrasi payment gateway penuh.

### 4. Susun Kerangka Copy Landing Page

Tulis copy konkret dalam bahasa hasil bisnis (bukan daftar istilah teknis internal):

- **Hero:** Judul 1 kalimat tentang hasil utama + subjudul untuk siapa + 1 tombol CTA dominan (mis. "Jadwalkan Demo Pilot" atau "Coba Gratis 14 Hari").
- **Masalah vs. Solusi:** Kontras singkat antara cara lama yang ribet dengan alur baru dalam 3 langkah sederhana.
- **Bukti Nyata:** Demo interaktif, contoh output asli, atau studi kasus pilot pertama (jangan mengarang testimoni palsu).
- **Pricing Transparan:** Tabel 2-3 tier dengan penanda paket rekomendasi.
- **FAQ Penjawab Keraguan:** Jawab 4-5 keberatan terbesar pembeli (keamanan data, kepatuhan legal, cara integrasi, batas kuota, dan kemudahan berhenti langganan).

### 5. Rencana Akuisisi 10 Pelanggan Pertama (2-4 Minggu)

- Pilih **maksimal 2 kanal langsung** tanpa iklan berbayar besar: (a) outreach hangat ke jaringan profesional/komunitas relevan, (b) demo kasus nyata (*build-in-public* / studi kasus teknis), atau (c) konversi dari pengguna proyek sendiri.
- Siapkan 1 templat pesan outreach singkat (< 100 kata): sebut konteks relevan, 1 masalah spesifik, tawaran diskusi/demo singkat, dan tanpa tekanan jual keras.
- Tetapkan **Kriteria Keputusan** di akhir periode uji:
  - **Lanjut (Scale):** Minimal target komitmen tercapai (mis. >= 30% dari 10 wawancara bersedia pilot/bayar).
  - **Iterasi Pesan/Harga:** Masalah terbukti nyata, tetapi harga atau kemasan belum cocok.
  - **Pivot / Potong Lingkup:** Mayoritas responden tidak merasa masalah cukup mendesak untuk dibayar.

## Gotchas

- **Menjual spesifikasi teknis ke pembeli bisnis:** Pembeli B2B membeli penghematan waktu, keandalan, dan pengurangan risiko, bukan nama framework atau arsitektur internal.
- **Menyamakan pendaftar waitlist gratis dengan validasi bayar:** Orang mudah menaruh email secara gratis; uji kesediaan bayar dengan menyebut angka nyata.
- **Mengarang testimoni, logo klien, atau angka pasar:** Merusak kepercayaan B2B secara instan; pakai contoh hasil nyata atau label "Pilot" secara jujur.
- **Membangun payment gateway sebelum ada pembeli:** Invoice manual cukup untuk 5-10 klien pertama dan menghemat minggu-minggu waktu development.

## Checklist

- [ ] ICP spesifik (pengguna vs. pembeli) dan alternatif saat ini terdefinisi jelas
- [ ] Skrip wawancara bebas pertanyaan menjebak dan diakhiri permintaan komitmen nyata
- [ ] Struktur pricing maks. 3 tier selaras dengan unit economics dan margin aman
- [ ] Copy landing page fokus pada hasil nyata, bebas jargon kosong dan testimoni palsu
- [ ] Rencana outreach 2-4 minggu dan kriteria Go/Iterate/Pivot tertulis eksplisit

## Keluaran Akhir (Serah Terima)

```yaml
gtm_validation_handoff:
  skill: product-validation-gtm
  icp: "<segmen target spesifik>"
  validation_goal: "<mis. 5-10 wawancara, 3 pilot berbayar>"
  pricing_model: "<mis. kredit berbobot / langganan 3 tier>"
  assumptions: []
  decision_criteria: "<syarat go / iterate / pivot>"
```
