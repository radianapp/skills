---
name: product-blueprint-architect
description: >-
  Bimbing brainstorming ide aplikasi, produk, atau layanan dari nol sampai
  menjadi paket blueprint siap implementasi dalam satu ZIP: discovery terarah,
  kritik konstruktif (stress-test bisnis, legal, kapasitas, biaya), diagram alur
  interaktif opsional, lalu dokumen konsisten (README, visi, PRD, user story,
  ADR, wireframe, desain database, QA/UAT, deployment, legal). Pakai saat user
  bilang "aku punya ide aplikasi", "bantu rancang produk dari awal", "validasi
  ide dan arsitektur ini", "kritik rancanganku", "buatkan blueprint lengkap",
  atau ide masih mentah dan belum ada PRD. Bukan untuk PRD tunggal yang
  masalahnya sudah jelas (pakai product-prd), satu keputusan teknis (arch-adr),
  desain arsitektur satu fitur (arch-design), atau menulis kode.
metadata:
  version: "1.0.0"
  status: active
  domain: product
  type: process
  phase: discover
  roles: "product-manager, architect, business-analyst, lead-agent"
  tags: "blueprint, brainstorming, discovery, architecture, validation, documentation-bundle"
  inputs: "ide produk mentah (bebas bentuk); target pengguna; batasan tim, waktu, dan biaya; keputusan yang sudah dibuat"
  outputs: "folder blueprint (README + docs/01-10 Markdown, render HTML, opsional diagram alur) dan satu ZIP; ringkasan keputusan dan asumsi; handoff"
  next: "product-prd, product-user-story, arch-adr, arch-design, design-wireframe-spec"
  dependencies: "Opsional: doc-html-render untuk HTML, product-prd/product-user-story/arch-adr/design-wireframe-spec untuk memperdalam tiap dokumen; Python 3 untuk scripts/pack_blueprint.py"
  limitations: "Menghasilkan blueprint tingkat konsep, bukan desain final per fitur; angka pasar dan biaya yang tidak diberikan user ditandai asumsi, bukan dikarang; tidak menulis kode atau menyetujui keputusan atas nama user"
  example: "Aku punya ide aplikasi pelacak harga tanah per kecamatan, tim cuma 2 orang. Bantu brainstorming, kritik jujur, lalu buatkan paket blueprint lengkapnya"
  last-reviewed: "2026-12-10"
---

# Product Blueprint Architect

Mengubah ide mentah menjadi paket blueprint (bisnis, arsitektur, dokumentasi) yang
konsisten dan siap diimplementasikan. Nilai skill ini ada di **urutan dan kejujuran**:
ide dipertajam dan diuji dulu, baru didokumentasikan. Dokumen yang ditulis di atas ide
yang belum diuji hanya merapikan asumsi yang salah.

Skill ini adalah pemandu tingkat atas. Untuk kedalaman satu dokumen, rujuk skill
spesialis (lihat "Peta ke skill lain"); jangan menduplikasi aturannya di sini.

## Prinsip

- **Sikap, bukan menu.** Beri satu rekomendasi utama yang paling realistis untuk
  skala tim user, dengan alasan dan satu alternatif terdekat. Banyak opsi tanpa sikap
  memindahkan beban memutuskan kembali ke user yang justru sedang mencari arahan.
- **Uji sebelum menulis.** Kritik jujur di awal murah; menemukan masalah legal atau
  biaya setelah 10 dokumen jadi mahal.
- **Unit economics sejak hari pertama.** Arsitektur yang tidak sesuai dengan cara
  produk menghasilkan uang dan biaya operasionalnya akan dirombak nanti.
- **Asumsi diberi label, tidak dikarang.** Angka pasar, kapasitas, dan biaya yang
  tidak diberikan user ditulis sebagai asumsi dengan cara memverifikasinya. Angka
  karangan yang rapi akan diperlakukan sebagai fakta oleh pembaca berikutnya.
- **Satu sumber kebenaran per keputusan.** Keputusan dicatat sekali (Decision Log dan
  ADR), dokumen lain merujuknya. Revisi menjalar ke semua dokumen terdampak.
- **Deterministik dulu, AI belakangan.** Tugas mekanis (parsing, jadwal, validasi)
  dikerjakan kode biasa; AI hanya untuk yang benar-benar butuh penilaian. Ini
  menekan biaya dan membuat perilaku bisa diuji.
- **Ikuti konvensi project.** Jika ada `AGENTS.md`, `docs/`, atau `.doc-html-render.yaml`,
  lokasi, bahasa, dan gaya dokumen mengikuti itu. Default di bawah dipakai bila tidak ada.

## Alur Kerja

Mode interaktif: jalankan per fase dan tunggu jawaban user di tiap gerbang. Mode
non-interaktif (dipanggil agen): jalankan semua fase, tulis pertanyaan yang tak
terjawab ke "Open Questions" dan tandai asumsinya; jangan berhenti menunggu.

### 0. Baca konteks

Baca `AGENTS.md`/konvensi project, dokumen yang sudah ada (PRD, ADR, README), dan
cek apakah ini **blueprint baru** atau **revisi** blueprint yang ada (cari
`docs/blueprint/` atau `DECISIONS.md`). Revisi: perbarui di tempat dan naikkan versi,
jangan membuat paket kedua.

### 1. Discovery terarah

Pahami masalah, pengguna, dan tujuan bisnis sebelum menyentuh teknis.

- Maksimal 1 sampai 3 pertanyaan tajam per putaran, hanya yang mengubah arsitektur
  atau bisnis (siapa pembayar, skala 12 bulan, data sensitif, batas tim dan anggaran).
- Pisahkan ruang pengguna akhir dari ruang operasional (Admin Console dengan
  autentikasi terpisah) bila ada kontrol sensitif.
- Rangkum hasil sebagai **Discovery Brief** (masalah, pengguna, nilai inti, batasan,
  anti-goals, asumsi) dan minta user mengoreksi sebelum lanjut. Template di
  `references/template-dokumen.md`.

Gerbang: Discovery Brief dikonfirmasi user (atau ditandai asumsi pada mode non-interaktif).

### 2. Kritik konstruktif dan stress-test

Audit rancangan secara objektif sebelum dokumen disusun. Pakai daftar di
`references/kritik-stress-test.md`: kelayakan bisnis dan monetisasi, legal dan
kepatuhan, bottleneck teknis (storage, bandwidth, RAM, latensi, kuota API/LLM),
risiko fokus terpecah, dan kompleksitas berlebih untuk ukuran tim.

- Sampaikan temuan terurut berat, tiap temuan dengan **dampak** dan **saran perbaikan**.
  Kritik tanpa jalan keluar hanya membuat user ragu.
- Catat setiap revisi user ke **Decision Log** (`DECISIONS.md`) dan terapkan konsisten
  ke seluruh lapisan desain.
- Temuan yang membuat ide tidak layak harus dikatakan terus terang, lengkap dengan
  opsi pivot atau potong lingkup. Jangan lanjut menyusun 10 dokumen untuk ide yang
  baru saja dinilai tidak layak.

Gerbang: user memilih lanjut, ubah arah, atau berhenti.

### 3. Diagram alur interaktif (opsional)

Buat bila aktor, alur data, atau proses sudah kompleks (lebih dari kira-kira lima
aktor atau tahap, atau ada percabangan AI vs non-AI). Tujuannya menyamakan persepsi
sebelum spesifikasi dikunci. Spesifikasi lengkap ada di `references/diagram-alur.md`.

### 4. Susun paket dokumentasi

Susun bertahap, bukan sekaligus di giliran pertama. Urutan menjaga konsistensi
karena dokumen belakangan bergantung pada yang depan:

| # | Berkas | Isi inti | Skill pendalaman |
|---|---|---|---|
| 00 | `README.md` | ringkasan eksekutif, arsitektur, stack, roadmap fase, peta dokumen | - |
| 01 | `docs/01-VISION-MISSION.md` | visi, tesis pasar, persona, monetisasi, anti-goals | - |
| 02 | `docs/02-PRD.md` | scope, modul fungsional, MoSCoW, NFR, edge case | `product-prd` |
| 03 | `docs/03-USER-STORIES.md` | aktor, epic, story, acceptance criteria teruji | `product-user-story` |
| 04 | `docs/04-ADR.md` | keputusan teknis kunci bernomor, tiap satu dengan trade-off | `arch-adr` |
| 05 | `docs/05-WIREFRAME.md` | UI/UX mobile-first, komponen, peta interaksi dan endpoint | `design-wireframe-spec` |
| 06 | `docs/06-DATABASE-DESIGN.md` | tabel inti, relasi, indeks, retensi data | `arch-design` |
| 07 | `docs/07-QA-UAT.md` | piramida tes, matriks test case, gerbang rilis | `qa-uat-release` |
| 08 | `docs/08-DEPLOYMENT-CICD.md` | infrastruktur, jaringan, worker, backup, monitoring | `ops-deploy-vps` |
| 09 | `docs/09-LEGAL-COMPLIANCE.md` | privasi, hak cipta/TOS, takedown, audit | `sec-baseline` |
| 10 | `docs/10-WORKFLOW-DIAGRAM.html` | diagram dari langkah 3, bila dibuat | - |

Aturan isi dan template per dokumen ada di `references/template-dokumen.md`.
Heading template tetap Bahasa Inggris; isi mengikuti bahasa user. Dokumen yang tidak
relevan (mis. wireframe untuk layanan API murni) ditulis satu kalimat "Tidak berlaku
karena ..." agar penghilangan terlihat disengaja; tabel peta dokumen di README tetap
memuatnya.

Keterlacakan: setiap FR di PRD punya story, setiap keputusan teknis punya ADR, setiap
tabel database punya modul pemilik. Cek di langkah 5.

### 5. Validasi konsistensi

Sebelum mengemas, jalankan pemeriksaan silang (daftar lengkap di
`references/template-dokumen.md` bagian "Cek konsistensi"):

- Istilah, nama aktor, dan nama modul sama di semua dokumen; tidak ada istilah lama
  dari keputusan yang sudah direvisi.
- Tiap FR Must punya story; tiap ADR tercermin di README/stack; angka kapasitas di
  README, NFR, dan deployment tidak saling bertentangan.
- Tidak ada `TODO`, placeholder, atau rahasia (token, password) tersisa.
- Semua asumsi terdaftar di satu tempat (Open Questions di README) dengan cara
  memverifikasinya.

### 6. Render dan kemas ZIP

1. Render tiap `.md` ke HTML mandiri lewat skill `doc-html-render` (sidebar daftar
   isi, tema terang/gelap, cetak). Markdown adalah sumber; jangan edit HTML manual.
   Tanpa `doc-html-render`, serahkan Markdown dan katakan HTML belum dirender.
2. Verifikasi HTML: buka di browser atau katakan terus terang bila belum diverifikasi
   secara visual. Cek struktur saja tidak membuktikan tampilan.
3. Kemas dengan `python scripts/pack_blueprint.py <folder-blueprint> -o <nama>.zip`.
   Skrip menolak paket bila berkas wajib hilang, ada `TODO`, atau pola rahasia, dan
   mencatat daftar isi di `MANIFEST.txt`.
4. Serahkan **satu** ZIP kepada user, plus ringkasan pendek: keputusan utama, asumsi
   yang masih terbuka, dan langkah berikutnya. Jangan menampilkan puluhan berkas
   terpisah di chat.

Setiap revisi dari user: perbarui semua dokumen terdampak, ulangi langkah 5, bangun
ulang ZIP, dan naikkan versi di README (changelog satu baris).

## Peta ke skill lain

- Ingin PRD lebih dalam dari ringkasan paket: `product-prd`, lalu `product-user-story`.
- Satu keputusan teknis besar: `arch-adr`. Desain C4/ERD per fitur: `arch-design`.
- Layar kompleks: `design-wireframe-spec`. Keamanan: `sec-baseline`.
- Siap dikerjakan: sinkronkan ke backlog (mis. `tool-rakit-new-task` bila proyek memakai RAKIT).

## Handoff

Akhiri dengan blok kecil agar agen berikutnya tidak membaca ulang semuanya:

```yaml
handoff:
  skill: product-blueprint-architect
  version_of_blueprint: "1.0"
  path: docs/blueprint/        # atau lokasi sesuai konvensi project
  zip: <nama>.zip
  verdict: layak | layak-dengan-syarat | perlu-pivot
  decisions: DECISIONS.md
  open_questions: [<asumsi yang belum diverifikasi>]
  next: [product-prd, arch-adr]
```

## Gotchas

- Jangan melompat membuat 10 dokumen di giliran pertama sebelum arah produk, aktor,
  dan batasan teknis jelas.
- Sesi brainstorming menumpuk keputusan lama dan baru. Bersihkan istilah yang sudah
  direvisi sebelum menulis; keputusan terbaru menang dan tercatat di Decision Log.
- Jangan menyebut teknologi sebagai fakta di Vision dan PRD; teknologi hidup di ADR
  dan README. Saat stack berganti, cukup ubah itu.
- Estimasi kapasitas dan biaya selalu berupa rentang dengan asumsinya, bukan satu angka pasti.
- Jangan membanjiri chat dengan isi dokumen; isi ada di berkas, chat berisi ringkasan.
- Ide yang bersinggungan dengan data pribadi, scraping, hak cipta, atau regulasi
  sektoral (keuangan, kesehatan) wajib masuk stress-test legal sebelum dokumen lain.

## Checklist

- [ ] Discovery Brief dikonfirmasi user atau asumsinya diberi label
- [ ] Stress-test dijalankan; temuan punya dampak dan saran; verdict dinyatakan
- [ ] Decision Log memuat semua revisi user dan sinkron dengan ADR
- [ ] Dokumen disusun berurutan; yang tak berlaku ditulis alasannya
- [ ] Cek konsistensi lintas dokumen lulus (istilah, angka, keterlacakan FR ke story)
- [ ] Tidak ada TODO, placeholder, atau rahasia di paket
- [ ] HTML dirender dan diverifikasi (atau dinyatakan belum diverifikasi)
- [ ] `pack_blueprint.py` lulus; satu ZIP diserahkan beserta ringkasan dan handoff
