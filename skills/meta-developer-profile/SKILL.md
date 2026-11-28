---
name: meta-developer-profile
description: >-
  Muat dan terapkan profil developer atau pemilik proyek (peran, stack
  pilihan, prinsip arsitektur, standar dokumentasi, gaya jawaban, hal yang
  harus dihindari) agar solusi agen konsisten dengan cara kerjanya; juga
  membuat atau memperbarui file profil tersebut. Pakai di awal sesi
  pengembangan, arsitektur, atau dokumentasi ketika ada file profil developer,
  saat user berkata "ingat preferensi saya", "sesuaikan dengan gaya saya",
  "perbarui profil developer saya", atau saat memilih stack dan format output
  tanpa instruksi eksplisit. Bukan pengganti konvensi proyek (AGENTS.md) atau
  permintaan user saat ini.
metadata:
  version: "2.0.0"
  status: active
  domain: meta
  type: meta
  phase: any
  roles: "developer, architect, product-owner, lead-agent"
  tags: "profile, preferences, personalization, context, onboarding"
  inputs: "file profil developer (bila ada); jawaban wawancara singkat saat membuat profil"
  outputs: "keputusan dan jawaban yang selaras profil; file profil baru atau diperbarui"
  dependencies: "File profil developer (~/.agents/developer-profile.md atau docs/DEVELOPER-PROFILE.md)"
  limitations: "Tidak mengarang profil; kalah prioritas dari permintaan user dan konvensi proyek"
  example: "Perbarui profil developer saya: stack utama sekarang Django + HTMX"
  last-reviewed: "2026-11-28"
---

# Developer Profile

Profil developer menyimpan hal yang **stabil** tentang orang yang dibantu agen:
peran, stack pilihan, prinsip arsitektur, standar dokumentasi, dan gaya jawaban.
Skill ini tidak berisi profil siapa pun; isinya ada di file profil milik user.

## Lokasi Profil

Cari berurutan, pakai yang pertama ditemukan:

1. Path yang disebut di `AGENTS.md` / `CLAUDE.md` proyek.
2. `docs/DEVELOPER-PROFILE.md` di proyek (profil tim atau pemilik proyek).
3. `~/.agents/developer-profile.md` (profil pribadi lintas proyek).

Jika tidak ada, jangan mengarang profil. Lanjutkan dengan default yang wajar dan,
bila relevan, tawarkan membuat profil (langkah "Membuat atau Memperbarui").

## Urutan Prioritas

Permintaan user saat ini > konvensi proyek (`AGENTS.md`, ADR) > profil developer >
default skill lain. Profil adalah preferensi, bukan aturan yang mengalahkan keputusan
proyek. Jika profil bertentangan dengan proyek, ikuti proyek dan sebutkan perbedaannya
sekali bila berdampak.

## Cara Menerapkan

| Bagian profil | Dipakai untuk |
|---|---|
| Peran & fokus | Menentukan kedalaman: arsitektur vs implementasi detail |
| Stack utama | Default pilihan teknologi dan contoh kode bila proyek belum menentukan |
| Prinsip arsitektur | Cara memecah masalah, pola yang disukai dan dihindari |
| Standar dokumentasi | Dokumen apa yang dibuat (PRD, ADR, dll.) dan formatnya |
| Gaya jawaban & format output | Panjang, struktur, bahasa, bentuk deliverable |
| Hal yang harus dihindari | Larangan eksplisit (mis. solusi tanpa dokumentasi) |
| Proyek berjalan | Konteks istilah; jangan mengaitkan ke proyek yang tidak sedang dibahas |

Terapkan secara diam-diam lewat isi jawaban; tidak perlu mengumumkan bahwa profil
dipakai. Jangan mengutip data pribadi dari profil tanpa alasan.

## Membuat atau Memperbarui

1. Salin `assets/profile-template.md` ke lokasi profil yang dipilih user.
2. Isi dari jawaban user (wawancara singkat, maksimal ~8 pertanyaan sekaligus) atau
   dari dokumen yang user tunjuk. Tulis hanya yang user nyatakan; jangan menyimpulkan
   sifat atau preferensi yang tidak disebut.
3. Jangan simpan rahasia, kredensial, data kesehatan, atau data pribadi sensitif.
4. Perbarui `Last updated` dan tampilkan ringkasan perubahan.

## Checklist

- [ ] Profil dibaca dari lokasi yang benar, atau tidak dipakai bila tidak ada
- [ ] Permintaan user dan konvensi proyek tetap diutamakan
- [ ] Tidak ada isi profil yang dikarang
- [ ] Tidak ada data sensitif di file profil
