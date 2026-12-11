---
name: qa-test-strategy
description: >-
  Susun strategi pengujian berbasis risiko untuk fitur atau rilis: petakan
  risiko dan dampaknya, tentukan lapisan uji (unit, integrasi, kontrak, end-to-
  end, manual eksploratif), alokasikan usaha ke area berisiko tinggi, tetapkan
  kriteria masuk dan keluar, data uji, lingkungan, kasus negatif dan batas, yang
  sengaja tidak diuji beserta alasannya, dan cara mengukur kecukupan tanpa
  mengejar angka coverage semata. Pakai saat memulai fitur baru, merencanakan
  rilis, bertanya "apa saja yang perlu dites", "target coverage berapa",
  menyusun test plan, atau menilai apakah tes yang ada cukup. Bukan untuk
  menulis tes pytest rinci (stack-pytest-django) atau gerbang rilis (qa-quality-
  gate).
metadata:
  version: "1.0.0"
  status: active
  domain: qa
  type: process
  phase: verify
  roles: "qa-engineer, developer, architect"
  tags: "test-strategy, risk-based-testing, test-plan, coverage, test-pyramid"
  inputs: "deskripsi fitur atau rilis; PRD atau desain bila ada; daftar tes dan laporan coverage yang ada"
  outputs: "dokumen strategi uji (risiko, lapisan, kriteria masuk dan keluar, tidak diuji, ukuran kecukupan)"
  requires: ""
  next: "stack-pytest-django, qa-quality-gate, test-uat-release"
  dependencies: "laporan coverage dan daftar tes proyek (bila ada)"
  limitations: "Tidak menjalankan tes dan tidak menjamin tidak ada bug; strategi adalah rencana alokasi usaha. Belum diuji bersama agen sungguhan; tetap draft sampai evals lulus."
  example: "Fitur unggah dokumen akan rilis minggu depan, tes apa saja yang perlu disiapkan"
  last-reviewed: "2026-12-11"
---

# Strategi Pengujian

Waktu uji selalu terbatas. Strategi menjawab satu pertanyaan: ke mana usaha uji diarahkan supaya
risiko yang paling mahal tertutup lebih dulu, dan apa yang secara sadar dilepas.

## Prinsip

- **Risiko memimpin.** Area dengan kemungkinan gagal dan dampak tinggi (uang, data pelanggan,
  keamanan, hukum) mendapat uji terdalam.
- **Coverage adalah alat baca, bukan target.** Angka tinggi dengan tes tanpa asersi bermakna palsu.
  Gunakan untuk menemukan area gelap, bukan untuk menyatakan selesai.
- **Uji di lapisan termurah yang menangkap risikonya.** Logika di unit, kontrak antar komponen di
  integrasi, alur kritis saja di end-to-end.
- **Yang tidak diuji ditulis.** Daftar "tidak diuji dan mengapa" adalah bagian strategi, dengan
  pemilik risiko yang menerima.
- **Jujur soal bukti.** Strategi tidak menyatakan hasil uji yang belum dijalankan.

## Langkah

### 1. Pahami yang diuji

Tujuan fitur, pengguna, alur utama, integrasi, data yang disentuh, perubahan terhadap perilaku lama.
Baca PRD atau desain bila ada; yang tidak jelas dicatat sebagai pertanyaan.

### 2. Peta risiko

| Risiko | Kemungkinan | Dampak | Skor | Lapisan uji |
|---|---|---|---|---|
Skor = kemungkinan x dampak (1-3 masing-masing). Sertakan risiko fungsional, keamanan, data,
performa, kompatibilitas, dan operasional (rollback, migrasi).

### 3. Lapisan dan alokasi

Tentukan untuk tiap risiko: unit, integrasi, kontrak, end-to-end, eksploratif manual, atau
non-fungsional (beban, keamanan, aksesibilitas). Rule of thumb: banyak unit, sedang integrasi,
sedikit e2e pada alur yang jika rusak merugikan bisnis.

### 4. Kasus uji kunci

Per risiko skor tinggi: jalur normal, kasus batas (kosong, maksimum, karakter khusus, zona waktu),
kasus negatif (masukan salah, tidak berwenang, dependensi mati), idempotensi dan pengulangan.

### 5. Data dan lingkungan

Data sintetis, tanpa data pelanggan asli; cara reset; lingkungan yang mirip produksi untuk e2e;
penanganan layanan eksternal (stub, sandbox).

### 6. Kriteria masuk dan keluar

- Masuk: build hijau, lingkungan siap, data uji tersedia, kriteria penerimaan tertulis.
- Keluar: semua risiko skor tinggi punya tes lulus, tidak ada defect blocker terbuka, defect major
  punya keputusan tertulis, hasil dicatat apa adanya.

### 7. Ukuran kecukupan

Pakai gabungan: risiko tertutup (dari peta), coverage cabang pada modul inti sebagai petunjuk,
mutation testing atau tinjau asersi pada sampel, defect yang lolos ke produksi. Bila user
menuntut angka coverage tertentu, jelaskan batasnya dan tawarkan target per modul berbasis
risiko, bukan 100% merata.

### 8. Tidak diuji

Tabel: area, alasan, risiko yang diterima, siapa yang menerima.

## Format

Dokumen berjudul English (Scope, Risks, Test levels, Key cases, Data and environment,
Entry and exit criteria, Adequacy measures, Out of scope), isi mengikuti bahasa tim.

## Checklist

- [ ] Peta risiko bersekor dan dipakai untuk mengalokasikan usaha
- [ ] Lapisan uji dipilih per risiko, bukan merata
- [ ] Kasus batas dan negatif tertulis untuk risiko tinggi
- [ ] Data uji sintetis; lingkungan dan stub jelas
- [ ] Kriteria masuk dan keluar terukur
- [ ] Coverage diperlakukan sebagai petunjuk, bukan target tunggal
- [ ] Bagian tidak diuji ada beserta penerima risiko

## Keluaran akhir (serah terima)

```yaml
strategy_result:
  file: ""
  high_risks: []
  levels_planned: []
  out_of_scope: []
  entry_criteria_defined: true
  exit_criteria_defined: true
  open_questions: 0
```
