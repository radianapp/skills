# Panduan Section PRD

Baca saat menulis atau mereview PRD dan ada section yang terasa lemah. Setiap
bagian berisi: tujuan, contoh buruk dan baik, serta kesalahan umum.

## Daftar Isi
1. Background & Problem
2. Goals & Non-Goals
3. Success Metrics
4. Users & Personas
5. Scope (beda dengan Non-Goals)
6. Key User Scenarios
7. Functional Requirements
8. Non-Functional Requirements
9-13. Assumptions, Dependencies, Risks, Open Questions, Revision History

---

## 1. Background & Problem
**Tujuan**: pembaca yang tidak ikut rapat bisa paham kenapa ini penting sekarang.

- Buruk: "Kita butuh sistem notifikasi pakai WebSocket."
  (Itu solusi, dan solusi teknis.)
- Baik: "38% invoice dalam 3 bulan terakhir dibayar lewat jatuh tempo, rata-rata
  telat 11 hari. Tim finance (4 orang) menghabiskan sekitar 6 jam per minggu
  menelepon pelanggan. Alasan paling sering dari pelanggan: 'lupa' atau 'tidak
  lihat emailnya'."

Kesalahan umum: tanpa bukti; langsung menjelaskan solusi; masalah yang belum
dikonfirmasi user ditulis sebagai fakta (tandai `[ASUMSI]`).

## 2. Goals & Non-Goals
**Tujuan**: menetapkan hasil (outcome), bukan keluaran (output).

- Goal buruk: "Membangun fitur pengingat." (output)
- Goal baik: "**G-01**: Mengurangi invoice yang dibayar terlambat."
- Non-goal baik: "Penagihan otomatis lewat payment gateway. Inisiatif terpisah,
  butuh review legal lebih dulu."

Beda Goal, Non-Goal, dan Out of Scope:
- **Non-Goal**: *hasil atau masalah* yang sengaja tidak diselesaikan di versi ini.
- **Out of Scope**: *deliverable atau fitur* yang tidak dibangun di versi ini,
  walaupun sebenarnya mendukung goal.

## 3. Success Metrics
**Tujuan**: membuat "selesai dan berhasil" bisa diukur. SMART: Specific,
Measurable, Achievable, Relevant, Time-bound.

- Buruk: "User makin senang." / "Telat bayar berkurang."
- Baik: `M-01 | Persentase invoice dibayar lewat jatuh tempo | G-01 | 38% | ≤ 20% | 90 hari setelah rilis | laporan DB billing`

Tambahkan **guardrail**: metric yang tidak boleh memburuk saat mengejar target,
misalnya "tingkat unsubscribe email tagihan tetap < 2%".

Belum ada baseline? Jangan dikarang. Tulis "belum diketahui" di tabel dan tambahkan
Open Question: "OQ-02: Berapa persentase keterlambatan saat ini? Pemilik: Finance."

Target belum disebut user? Boleh mengusulkan angka, asal setiap angka usulan diberi
tanda di sel yang sama dan dikumpulkan di satu Open Question yang memblokir:

- Buruk: `M-04 | Pengingat terkirim | G-01 | belum ada | ≥ 95% | 30 hari | log kirim`
  (angka usulan tanpa tanda, terbaca sebagai target yang sudah disepakati)
- Baik: `M-04 | Pengingat terkirim | G-01 | belum ada | ≥ 95% [ASUMSI] | 30 hari | log kirim`
  plus "OQ-09: Apakah target M-01..M-04 disepakati? Pemilik: Head of Finance. Blocking: Yes."

Aturan yang sama berlaku untuk ambang guardrail dan angka di NFR.

## 4. Users & Personas
Jelaskan konteks dan job-to-be-done, bukan demografi.
- Baik: "Staf finance yang merekonsiliasi 300+ invoice per bulan dan menagih yang
  terlambat lewat telepon; ingin fokus ke kasus khusus, bukan pengingat rutin."

## 5. Scope
Tulis deliverable yang konkret. Setiap item In Scope sebaiknya terpetakan ke
minimal satu FR. Item Out of Scope menyebut ke mana perginya ("v2", "PRD terpisah",
"tidak akan dibuat").

## 6. Key User Scenarios
3 sampai 7 narasi singkat yang mencakup alur utama dan edge case terpenting.
Gunanya membantu reviewer menemukan FR yang terlewat; ini belum user story.

## 7. Functional Requirements
- Satu perilaku per FR, bisa diuji, dengan pola "Sistem harus ...".
- Buruk: "FR-03: Pengingat harus pintar dan fleksibel."
- Baik: "FR-03: Sistem harus mengirim pengingat 3 hari sebelum jatuh tempo ke
  kontak billing pada invoice. | Must | G-01"
- Jangan menulis implementasi ("pakai cron job"). Itu bagian ADR.

## 8. Non-Functional Requirements
Terukur dan netral teknologi.
- Buruk: "Cepat dan aman."
- Baik: "NFR-01 | Performance | Daftar invoice tampil p95 < 1 detik untuk 10 ribu invoice"
- Baik: "NFR-02 | Privacy | Isi pengingat tidak menampilkan nominal ke kontak non-billing"

## 9. Assumptions & Constraints
Asumsi adalah keyakinan yang dipakai tanpa bukti; masing-masing perlu cara untuk
divalidasi (biasanya lewat Open Question). Batasan adalah hal yang tetap: tenggat,
anggaran, regulasi, platform, ukuran tim.

## 10. Dependencies
Sebutkan ketergantungan dan arahnya: "Bergantung pada: data kontak pelanggan yang
lengkap (tim CRM)." "Memblokir: PRD kebijakan penagihan."

## 11. Risks
Risiko produk, delivery, dan adopsi, bukan hanya risiko teknis.
- Contoh: "Pelanggan menganggap pengingat sebagai spam | Medium | High | Batasi
  2 pengingat per invoice; pelanggan bisa menonaktifkan pengingat sebelum jatuh tempo."

## 12. Open Questions
Setiap hal yang belum diketahui punya ID, pemilik, dan tanggal "dibutuhkan paling
lambat". Tandai mana yang memblokir perpindahan dari Draft ke Review. Section ini
boleh kosong hanya jika memang tidak ada yang belum diketahui.

## 13. Revision History
Satu baris per versi. Jelaskan apa yang berubah dan kenapa, misalnya "0.2: integrasi
payroll dipindah ke Out of Scope setelah review stakeholder."
