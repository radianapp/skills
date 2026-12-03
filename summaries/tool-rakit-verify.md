---
name: tool-rakit-verify
source_hash: 71bda055ae33
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini adalah pemeriksaan akhir sebelum pekerjaan (tiket) RAKIT diserahkan ke tim penguji. Ia memastikan pekerjaan benar-benar selesai, lalu melaporkan hasilnya dengan jujur.

## Untuk apa
Skill ini membantu memastikan sebuah pekerjaan layak diuji oleh tim QA. Pemeriksaan ini disebut gerbang G2 di RAKIT.

Yang dicek:
- Semua daftar tugas pada tiket sudah dicentang.
- Kode lolos pemeriksaan kerapian dan pengujian otomatis.
- Ada bukti bahwa pengujian benar-benar berjalan.
- Tidak ada berkas yang diubah di luar area yang diizinkan untuk tiket itu.

Hasilnya laporan singkat. Isinya: tiket siap diuji, atau daftar yang harus diperbaiki.

## Dipakai di mana
Dipakai di RAKIT, yaitu sistem pengelolaan tiket pekerjaan. Skill ini jalan setelah pembuatan fitur atau perbaikan selesai dan sebelum tahap uji oleh QA atau pengguna.

Skill ini aktif saat pekerjaan tiket selesai, saat seseorang mengetik `/rakit-verify`, atau saat ada yang bertanya "siap QA?".

## Siapa yang memakai
- Developer yang baru menyelesaikan tiket.
- QA engineer yang ingin tahu apakah tiket layak diterima.
- Agen AI pemimpin (lead agent) yang mengatur pekerjaan.

Calon pemakai non-teknis cukup membaca laporannya.

## Contoh kasus
Sari adalah developer. Ia baru selesai mengerjakan tiket W-001, yaitu perbaikan halaman laporan.

Ia meminta asisten AI memeriksa kesiapan tiket. Asisten melihat dua dari delapan tugas di daftar belum dicentang. Asisten berhenti dan menyebutkannya.

Sari menyelesaikan dua tugas itu. Asisten menjalankan pemeriksaan lagi. Kerapian kode bersih, semua pengujian lulus, dan tidak ada berkas di luar area yang diizinkan.

Karena halaman laporan terlihat oleh pengguna, asisten meminta tangkapan layar asli. Lalu asisten menyusun tabel hasil dan mencatatnya ke server. Tiket W-001 dinyatakan siap QA, dengan catatan bahwa buktinya dijalankan langsung, bukan hanya diklaim.

## Mengapa perlu
Tanpa pemeriksaan ini, pekerjaan setengah jadi bisa sampai ke tim penguji. Itu membuang waktu mereka.

Skill ini juga menjaga kejujuran laporan. Ia membedakan bukti yang benar-benar dijalankan sistem dari bukti yang hanya dilaporkan seseorang. Bukti jenis kedua tidak boleh disebut "lulus terukur".

Skill ini juga melarang menyatakan lulus untuk langkah yang tidak dijalankan.

## Bekerja bersama skill lain
- `tool-rakit`: skill dasar RAKIT yang harus ada lebih dulu. Ia juga memuat aturan menjaga kerahasiaan berkas sensitif.
- `qa-quality-gate`: melengkapi pemeriksaan dengan analisis kode, keamanan, dan cakupan pengujian.
- `tool-rakit-uat`: langkah berikutnya. Ia dipakai untuk menguji perubahan yang terlihat oleh pengguna.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Tiket RAKIT yang sedang dikerjakan, dengan daftar tugasnya di berkas `TASKS.md`.
- Pengaturan perintah pemeriksaan di `rakit.yaml`. Bila kosong, perintah itu tidak dijalankan dan hasilnya hanya berstatus "dilaporkan".
- Tangkapan layar atau rekaman asli, bila tiket menyangkut tampilan.

**Yang didapat**
- Tabel hasil pemeriksaan: tugas, kerapian kode, pengujian, status verifikasi, dan area berkas.
- Status tiket: siap QA, atau daftar perbaikan.
- Ringkasan serah terima yang mencatat sumber bukti dan apakah hasil sudah tercatat di server.

## Tips dan batasan
- Jangan pakai skill ini untuk membuat rencana uji pengguna (UAT). Untuk itu ada `tool-rakit-uat`.
- Jangan pakai untuk merilis versi. Itu tugas `tool-rakit-release`.
- Isi pengaturan `rakit.yaml` lebih dulu. Kalau kosong, hasilnya hanya klaim yang belum terbukti.
- Penutupan otomatis tiket tanpa peninjau hanya boleh dipakai jika diminta secara eksplisit untuk tiket itu.
