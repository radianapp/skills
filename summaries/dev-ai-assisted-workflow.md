---
name: dev-ai-assisted-workflow
source_hash: f1a9dda9d656
generated: 2026-12-02
model: "default CLI"
---

## Singkatnya
Skill ini mengatur cara kerja harian bersama AI saat membuat fitur baru atau memperbaiki masalah di program. Tujuannya agar hasil kerja AI jelas, terbukti benar, dan tetap dipahami oleh manusia.

## Untuk apa
AI bisa menulis program dengan cepat, tetapi hasilnya belum tentu benar. Skill ini memberi urutan kerja yang rapi supaya hal itu tidak terjadi.

Urutannya:
- Pahami dulu apa yang diminta.
- Buat rencana bila pekerjaannya rumit.
- Kerjakan.
- Buktikan hasilnya benar.
- Jelaskan hasilnya dengan bahasa yang mudah dipahami.

Skill ini juga mengatur cara mencari penyebab masalah (bug), cara mengenal program yang belum dikenal, dan cara menulis catatan di dalam program.

## Dipakai di mana
- Saat membuat fitur baru, misalnya menambah tombol unduh laporan.
- Saat memperbaiki kesalahan di program.
- Saat mulai bekerja di proyek yang belum dikenal.

## Siapa yang memakai
Pemakai utamanya adalah developer (pembuat program) dan agen AI pemimpin yang mengatur pekerjaan. Manajer dan staf tidak perlu menjalankannya. Mereka cukup tahu bahwa pekerjaan sudah diperiksa dengan cara yang benar.

## Contoh kasus
Sari adalah staf operasional. Ia meminta tim menambahkan fitur "unduh laporan dalam format tabel" di aplikasi laporan.

AI memulai dengan memeriksa permintaan itu. Ia bertanya: laporan bagian mana, dan apa tandanya fitur dianggap selesai? Sari menjawab bahwa file harus bisa dibuka di Excel dan isinya sama dengan yang tampil di layar.

Karena perubahannya cukup besar, AI menulis rencana dulu. Rencana itu memuat langkah kerja, risiko, dan pemeriksaan yang akan dibuat. Setelah itu AI mengerjakan fitur dan menjalankan pemeriksaan otomatis. Ia melaporkan perintah yang dijalankan dan hasilnya, bukan sekadar menulis "sudah beres".

Karena perubahannya besar, pemeriksa lain yang tidak ikut menulis juga meninjau hasilnya. Di akhir, AI menjelaskan ke Sari bagaimana fitur itu bekerja dan data apa yang terpengaruh.

Hasilnya, Sari menerima fitur yang sudah terbukti jalan. Tim juga punya catatan yang jelas bila nanti ada masalah.

## Mengapa perlu
- **Bukti, bukan klaim.** AI tidak boleh bilang "sudah selesai" tanpa hasil pemeriksaan. Kalau pemeriksaan tidak bisa dijalankan, AI harus mengatakannya terus terang.
- **Tidak melebar.** AI mengerjakan sebatas yang diminta. Usulan perapian lain dicatat sebagai saran.
- **Aman dari paket palsu.** AI kadang mengarang nama paket tambahan yang terdengar wajar. Penyerang bisa memakai nama karangan itu untuk menyelipkan program berbahaya. Karena itu paket baru dicek dulu. Bila tidak bisa dipastikan, AI harus bertanya sebelum memasangnya.
- **Masalah diperbaiki dari akarnya.** Saat ada kesalahan, AI mencari penyebab sebenarnya. Ia tidak sekadar menutupi gejalanya.
- **Rahasia terjaga.** Kata sandi dan kunci akses tidak dibaca, ditampilkan, atau disimpan sembarangan.

## Bekerja bersama skill lain
- **doc-module:** menulis dokumentasi modul setelah fitur selesai.
- **qa-quality-gate:** pemeriksaan mutu sebelum hasil dinyatakan layak.
- **product-* dan arch-*:** untuk menulis PRD (dokumen kebutuhan produk) dan ADR (catatan keputusan teknis). Hal itu bukan tugas skill ini.
- **dev-code-patterns:** untuk pola penulisan kode yang rapi.
- **tool-rakit:** dipakai di atas alur ini pada proyek yang memakai sistem tiket RAKIT.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Gambaran fitur atau laporan masalah, termasuk tanda kapan pekerjaan dianggap selesai.
- Aturan proyek, bila ada, dalam berkas AGENTS.md.
- Akses ke Git (pencatat riwayat perubahan) dan perintah pemeriksaan milik proyek.

**Yang didapat**
- Rencana pengerjaan.
- Program yang sudah diberi catatan penjelasan.
- Hasil pemeriksaan otomatis.
- Catatan perubahan (commit).
- Catatan penyebab masalah, bila ini perbaikan.

## Tips dan batasan
- Tulis permintaan dengan jelas, termasuk "selesai bila apa". Makin jelas, makin sedikit bolak-balik.
- Skill ini tidak cocok untuk menulis PRD atau ADR. Untuk itu pakai skill product-* atau arch-*.
- Skill ini juga tidak cocok untuk memilih pola penulisan kode. Untuk itu pakai dev-code-patterns.
- Skill ini tidak menentukan teknologi yang dipakai. Bila aturan proyek berbeda, aturan proyek yang diikuti.
- Untuk perubahan sangat kecil, seperti salah ketik, AI boleh langsung mengerjakan tanpa rencana panjang.
