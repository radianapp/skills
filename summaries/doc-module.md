---
name: doc-module
source_hash: 0ff5de4b9896
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini membuat catatan tertulis tentang cara sebuah fitur di aplikasi bekerja. Catatan itu dibuat dari kode yang benar-benar ada, bukan dari tebakan.

## Untuk apa
Aplikasi dibangun dari banyak bagian kecil yang disebut modul atau fitur. Skill ini membuat satu dokumen untuk setiap bagian. Isinya:

- Pintu masuk fitur dan siapa yang boleh memakainya.
- Perjalanan data dari awal sampai akhir. Termasuk hal yang jalan di belakang layar, seperti email otomatis.
- Aturan bisnis yang dijalankan fitur.
- Data apa saja yang ikut berubah.
- Apa yang terjadi saat ada yang salah, termasuk kesalahan yang tidak ditangani sama sekali.
- Cara mencoba fitur secara manual, dengan langkah yang bisa diikuti orang biasa.
- Alasan di balik pilihan teknis, batasan fitur, dan kelemahan yang terlihat.
- Hal lain yang dibutuhkan fitur agar bisa jalan.

Skill ini juga punya alat pemeriksa otomatis. Alat itu mengecek apakah lokasi file yang disebut benar-benar ada. Ia juga mencari data rahasia yang tidak sengaja tertulis, dan menandai dokumen yang sudah ketinggalan zaman.

## Dipakai di mana
- Setelah sebuah fitur selesai dibuat.
- Setelah fitur berubah cukup besar.
- Saat ada kode lama yang belum pernah dijelaskan secara tertulis.
- Saat Anda meminta, misalnya, "Dokumentasikan modul pengajuan cuti".

Dokumen disimpan di folder `docs/modules/` milik proyek.

## Siapa yang memakai
Pemakai utamanya adalah developer (penulis program), arsitek sistem, dan agen AI pemimpin kerja. Pembaca dokumennya adalah developer atau agen berikutnya yang akan memegang fitur itu. Staf dan manajer ikut mendapat manfaat. Mereka bisa memakai langkah uji manual yang ditulis dengan bahasa awam.

## Contoh kasus
Sebuah kantor punya fitur pengajuan cuti. Pembuatnya sudah pindah tugas, dan tidak ada catatan tertulis. Rina, developer baru, diminta memakai skill ini.

Rina menyebut nama fitur itu. Skill membaca kode dari pintu masuk sampai data tersimpan. Ia menemukan satu masalah. Jika pegawai mengisi tanggal selesai lebih awal dari tanggal mulai, aplikasi macet dan menampilkan halaman error. Masalah ini tidak ditangani siapa pun di dalam kode.

Skill tidak memperbaiki kode itu. Ia mencatat masalahnya di dokumen dan melaporkannya ke Rina. Hasilnya adalah satu dokumen lengkap, plus daftar masalah untuk dikerjakan terpisah.

## Mengapa perlu
- Orang yang baru memegang fitur tidak perlu menebak-nebak cara kerjanya.
- Dokumen yang salah lebih berbahaya daripada tidak ada dokumen. Karena itu setiap klaim harus bisa ditelusuri ke kode. Hal yang tidak terlihat ditulis "belum diketahui".
- Masalah tersembunyi ikut terungkap saat fitur dipelajari.
- Dokumen basi bisa dikenali, jadi pembaca tidak tertipu.

## Bekerja bersama skill lain
- **qa-quality-gate:** langkah sesudahnya. Ia memeriksa apakah fitur sudah layak dianggap selesai, dan dokumen modul menjadi salah satu syaratnya.
- **doc-api:** menjelaskan aturan sambungan API untuk pihak luar. Dokumen modul hanya menautkan ke sana.
- **arch-adr:** mencatat keputusan besar yang ditemukan tanpa catatan.
- **arch-design:** sumber rancangan awal. Bila kode ternyata menyimpang dari rancangan, selisihnya dicatat.
- **doc-html-render:** opsional, mengubah dokumen menjadi halaman yang enak dibaca di browser.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Kode fitur beserta pengujinya.
- Dokumen kebutuhan produk, cerita pengguna, atau catatan keputusan terkait (boleh kosong).
- Nama fitur yang mau didokumentasikan.

**Yang didapat**
- Dokumen fitur di `docs/modules/`.
- Daftar isi semua dokumen fitur.
- Laporan masalah yang ditemukan.
- Catatan serah terima: apa yang dibuat, bagaimana diperiksa, dan apa yang masih terbuka.

## Tips dan batasan
- Skill hanya menulis dokumen. Ia tidak mengubah kode.
- Pemeriksa otomatis hanya memastikan lokasi, nama, dan data rahasia. Ia tidak memastikan penjelasannya benar. Tetap perlu dibaca orang.
- Fitur yang sangat besar dipecah jadi beberapa dokumen.
- Tidak cocok untuk dokumentasi sambungan API ke pihak luar (pakai doc-api). Tidak cocok untuk mencatat satu keputusan arsitektur (pakai arch-adr). Tidak cocok untuk merancang fitur yang kodenya belum ada (pakai arch-design).
