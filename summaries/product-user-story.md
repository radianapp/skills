---
name: product-user-story
source_hash: 329ec992e615
generated: 2026-12-02
model: "default CLI"
---

## Singkatnya
Skill ini mengubah dokumen kebutuhan produk (PRD) menjadi daftar tugas kecil yang jelas. Setiap tugas ditulis dari sudut pandang pengguna, punya syarat "dianggap selesai", dan bisa dilacak ke kebutuhan asalnya.

## Untuk apa
Kebutuhan produk biasanya ditulis dalam kalimat besar dan umum. Tim sulit mengerjakannya langsung.

Skill ini memecahnya menjadi:

- **Kelompok besar** (disebut Epic), misalnya "pengajuan cuti".
- **Cerita pengguna** (User Story) di dalam tiap kelompok. Bentuknya: "Sebagai siapa, saya ingin apa, sehingga dapat manfaat apa."
- **Syarat selesai** (acceptance criteria) untuk tiap cerita, dalam pola "Jika... Ketika... Maka...".
- **Prioritas** (Must, Should, Could, Won't) dan perkiraan ukuran kerja.
- **Tabel pelacak** yang menunjukkan setiap kebutuhan sudah punya cerita atau belum.

Skill ini tidak membahas cara membangun. Ia hanya menjelaskan apa yang didapat pengguna.

## Dipakai di mana
Dipakai setelah PRD selesai dan sebelum desain teknis atau desain layar dimulai. Cocok saat menyiapkan daftar pekerjaan untuk satu putaran kerja tim (sprint). Juga dipakai saat PRD berubah dan daftar cerita perlu disesuaikan.

## Siapa yang memakai
- Product owner dan product manager.
- Business analyst (analis kebutuhan).
- Tim penguji (QA).
- Agen AI lain yang mengatur alur kerja.

## Contoh kasus
Rina adalah product owner aplikasi cuti karyawan. PRD-nya sudah ada, tetapi tim developer bingung harus mulai dari mana.

Rina meminta skill ini memecah PRD. Skill membaca PRD dan mengecek statusnya. Lalu ia membuat kelompok besar, misalnya "Pengajuan cuti". Di dalamnya ada cerita kecil seperti "Atasan diberi tahu saat ada pengajuan baru". Tiap cerita punya syarat selesai yang bisa dijawab ya atau tidak.

Hasilnya satu dokumen berisi daftar cerita, prioritas, dan tabel pelacak. Tabel itu menunjukkan semua kebutuhan penting sudah tertampung. Daftar ringkasnya siap disalin ke papan kerja tim.

Beberapa bulan kemudian PRD direvisi. Rina memakai skill ini lagi. Cerita yang berubah diperbarui. Cerita yang tidak lagi diperlukan ditandai "Dibatalkan", tidak dihapus.

## Mengapa perlu
- Tim punya pegangan yang jelas dan bisa diuji.
- Tidak ada kebutuhan penting yang terlewat.
- Tidak ada pekerjaan yang muncul diam-diam di luar PRD. Pekerjaan semacam itu diberi tanda "Di luar PRD".
- Angka dan nama pengguna tidak dikarang. Semuanya diambil dari PRD atau dari pengguna skill.
- Perubahan PRD mudah ditelusuri, karena riwayat tetap tersimpan.

## Bekerja bersama skill lain
- **product-prd**: menghasilkan PRD yang menjadi bahan utama skill ini.
- **arch-design**: memakai daftar cerita untuk merancang susunan teknis.
- **design-wireframe-spec**: memakai daftar cerita untuk merancang tampilan layar.
- **doc-html-render**: opsional, mengubah dokumen menjadi halaman yang enak dibaca di browser.
- **arch-adr**: tempat keputusan teknis dicatat. Keputusan itu sengaja tidak ditulis di cerita pengguna.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Dokumen PRD yang kebutuhannya sudah bernomor.
- Jika ada: standar "selesai" milik tim dan skala perkiraan ukuran kerja yang dipakai tim.

**Yang didapat**
- Dokumen cerita pengguna (file teks, plus versi halaman web bila skill render tersedia).
- Ringkasan daftar kerja yang siap disalin ke papan tim.
- Tabel pelacak dari kebutuhan ke cerita.
- Catatan hal yang perlu diputuskan tim, seperti kebutuhan tanpa cerita atau pertanyaan yang menahan pekerjaan.
- Catatan serah terima untuk skill berikutnya.

## Tips dan batasan
- Perkiraan ukuran kerja dari skill ini hanya saran. Tim perlu menilainya ulang bersama.
- Sebaiknya PRD sudah disetujui. Jika masih draf, hasilnya ditandai "Sementara" karena bisa berubah.
- Tidak cocok untuk menulis PRD. Untuk itu pakai skill product-prd.
- Tidak cocok untuk tugas teknis seperti membuat database atau menulis kode, dan tidak untuk keputusan arsitektur.
