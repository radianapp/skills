---
name: tool-rakit-status
source_hash: 66ae9ec839fd
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini menampilkan ringkasan kondisi pekerjaan di proyek RAKIT: proyek mana yang aktif, tiket apa yang sedang dipegang, dan sudah berapa persen daftar tugasnya selesai. Skill ini juga menyarankan langkah berikutnya.

## Untuk apa
Sebelum melanjutkan pekerjaan, orang perlu tahu posisi terakhir. Skill ini menjawabnya dalam satu tabel singkat.

Tabel itu memuat:
- nama proyek;
- apakah kunci akses (token) sudah terpasang;
- tiket yang sedang dipegang;
- apakah berkas petunjuk kerja (PROMPT.md) sudah ada;
- progres daftar tugas, dalam jumlah dan persen;
- tugas terbuka berikutnya;
- apakah pemeriksaan mutu (lint, test, e2e) sudah diatur.

Skill ini hanya membaca data yang ada di komputer. Skill ini tidak menghubungi server.

## Dipakai di mana
Dipakai di proyek yang memakai RAKIT. Skill ini jalan lewat asisten AI. Cara memanggilnya adalah mengetik `/rakit-status` atau `/tool-rakit-status`. Cara lain adalah bertanya, misalnya "status RAKIT", "tiket apa yang aktif", atau "progres tiket". Skill ini juga cocok dipakai sebelum melanjutkan pekerjaan di proyek RAKIT.

## Siapa yang memakai
- Developer, yang ingin tahu harus lanjut dari mana.
- Lead agent (asisten AI pengatur kerja), yang perlu membaca keadaan sebelum bertindak.
- Product owner (pemilik produk), yang ingin melihat progres tanpa membuka berkas teknis.

## Contoh kasus
Sari adalah product owner. Senin pagi ia ingin tahu sejauh mana tiket fitur laporan dikerjakan. Ia mengetik `/rakit-status` di asisten AI.

Asisten menampilkan tabel. Tiket aktifnya ada. Progresnya 6 dari 10 tugas, atau 60%. Tugas terbuka berikutnya juga tertulis jelas.

Sari jadi tahu pekerjaan masih berjalan dan belum selesai. Ia tidak perlu bertanya satu per satu ke tim. Asisten lalu menyarankan melanjutkan tugas yang masih terbuka.

## Mengapa perlu
- Orang tidak perlu menebak posisi pekerjaan.
- Semua informasi penting tampil di satu tempat.
- Kunci akses tidak pernah ditampilkan, jadi data rahasia tetap aman.
- Hal yang tidak bisa diketahui dari data lokal disebut apa adanya sebagai "tidak diketahui", tidak ditebak.

## Bekerja bersama skill lain
- **tool-rakit**: skill induk. Skill status ini membutuhkannya, dan skrip pemeriksa (`rakit_probe.py`) ada di sana.
- **tool-rakit-claim-ticket**: dipakai bila belum ada tiket aktif, untuk mengambil tiket baru. Pengambilan butuh persetujuan pengguna.
- **tool-rakit-verify**: dipakai bila semua tugas sudah selesai, untuk memeriksa hasil kerja.
- **doc-project-status**: pilihan untuk proyek yang tidak memakai RAKIT.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Folder kerja proyek RAKIT yang sudah terikat ke proyeknya.
- Berkas daftar tugas (TASKS.md) di proyek itu.

**Yang didapat**
- Tabel status yang ringkas dan mudah dibaca.
- Saran langkah berikutnya: ambil tiket baru, lanjutkan tugas, atau lakukan pemeriksaan akhir.
- Ringkasan singkat dalam format baku untuk diserahkan ke asisten atau orang lain.

## Tips dan batasan
- Persen progres dihitung dari seluruh daftar tugas. Jika berkas memuat banyak tiket, angkanya bukan milik satu tiket saja.
- Skill ini tidak tahu status tiket di server, misalnya siap, sedang ditinjau, atau selesai. Untuk itu, pakai perintah lain di RAKIT atau Web Console.
- Jika folder belum terikat ke proyek RAKIT, skill hanya melaporkan hal itu. Penyiapan awalnya butuh persetujuan pengguna.
- Tidak cocok untuk proyek yang tidak memakai RAKIT. Pakai doc-project-status untuk itu.
