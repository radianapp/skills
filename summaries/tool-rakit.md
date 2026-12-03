---
name: tool-rakit
source_hash: c8b48fe6a990
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini adalah buku panduan kerja untuk asisten AI di proyek yang diatur lewat RAKIT, yaitu sistem pengatur daftar tugas (tiket) dan pemeriksaan mutu. Skill ini memastikan asisten bekerja rapi, tetap di batas yang diizinkan, dan melapor apa adanya.

## Untuk apa
RAKIT menyimpan daftar pekerjaan, mencatat siapa yang mengerjakan apa, dan menahan pekerjaan di pintu-pintu pemeriksaan sebelum dianggap selesai.

Skill ini mengajarkan asisten AI cara bekerja di dalam sistem itu. Isinya:
- urutan kerja dari ide sampai rilis;
- tiga pintu pemeriksaan: spesifikasi (G1), pengujian (G2), dan rilis (G3);
- aturan menjaga data rahasia;
- cara memakai perintah RAKIT dengan benar, serta kapan harus berhenti dan bertanya.

Skill ini juga menjadi "pintu masuk" yang menunjuk ke skill RAKIT lain untuk tiap langkah.

## Dipakai di mana
- Di proyek yang punya folder `.rakit/` atau berkas `TASKS.md` milik RAKIT.
- Saat Anda menyebut RAKIT, tiket RAKIT, atau Web Console RAKIT.
- Saat Anda meminta "lanjutkan pekerjaan dari RAKIT".

## Siapa yang memakai
Pemakai langsungnya asisten AI. Yang memetik manfaatnya:
- pengembang (developer),
- pemilik produk,
- tim penguji (QA),
- pemimpin agen AI.

Manusia tetap memegang keputusan penting, seperti menutup tiket.

## Contoh kasus
Bu Rina, pemilik produk, ingin menambah fitur laporan bulanan. Ia meminta asisten AI melanjutkan pekerjaan dari RAKIT.

Asisten memeriksa status dan menemukan belum ada tiket aktif. Ia menampilkan tiket yang siap dikerjakan, lalu meminta persetujuan Bu Rina sebelum mengambil satu.

Setelah disetujui, asisten membaca kriteria keberhasilan dan folder yang boleh diubah. Ia bekerja hanya di folder itu, sambil menulis pengujian.

Saat menemui keraguan, asisten bertanya langsung kepada Bu Rina. Sesudah selesai, ia menjalankan pemeriksaan mutu, lalu menyerahkan laporan singkat. Tiket baru ditutup setelah Bu Rina mengesahkannya.

Hasilnya: pekerjaan tercatat, tidak ada file di luar batas yang berubah, dan tidak ada rahasia yang bocor.

## Mengapa perlu
- **Tidak asal menulis kode.** Asisten harus paham syarat keberhasilan dulu.
- **Tidak bertabrakan.** Satu tiket dipegang satu asisten pada satu waktu.
- **Aman.** Kata sandi dan kunci akses tidak boleh dibuka atau dicetak.
- **Jujur.** Laporan hanya berdasarkan hasil yang benar-benar terbaca, bukan perkiraan.
- **Ada kendali manusia.** Keputusan yang tak bisa ditarik kembali butuh izin Anda.

## Bekerja bersama skill lain
- **product-prd:** menyusun dokumen kebutuhan produk.
- **product-user-story:** memecah kebutuhan menjadi cerita pengguna dengan syarat keberhasilan.
- **arch-design, arch-adr, design-wireframe-spec:** menyusun rancangan teknis, catatan keputusan, dan rancangan layar.
- **tool-rakit-new-task:** mendaftarkan pekerjaan baru sebagai tiket.
- **tool-rakit-claim-ticket:** mengambil tiket untuk dikerjakan.
- **tool-rakit-status:** melihat keadaan pekerjaan saat ini.
- **tool-rakit-sync-progress:** melaporkan kemajuan ke sistem.
- **tool-rakit-ask-human:** bertanya kepada manusia saat ragu.
- **tool-rakit-verify:** menjalankan pemeriksaan mutu (G2).
- **tool-rakit-uat:** menyusun rencana uji penerimaan oleh pengguna.
- **tool-rakit-release:** menyiapkan rilis (G3).

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Folder proyek yang sudah memakai RAKIT, atau sambungan ke RAKIT.
- Kunci tiket, bila sudah tahu tiket mana yang dikerjakan (boleh kosong).
- Persetujuan Anda untuk langkah yang tak bisa dibatalkan.

**Yang didapat**
- Tindakan nyata di RAKIT, bukan sekadar pura-pura.
- Daftar to-do di `TASKS.md` yang terbarui.
- Dokumen sesuai pintu pemeriksaan.
- Laporan serah terima: tiket mana, apakah klaim terkonfirmasi, pintu mana yang dilewati, hasil pemeriksaan, apakah progres terkirim, dan pertanyaan yang masih terbuka.

## Tips dan batasan
- **Tidak cocok** untuk proyek tanpa RAKIT. Untuk dokumen kebutuhan produk, cerita pengguna, atau catatan keputusan biasa, pakai skill product-* dan arch-*.
- Menutup tiket, memilih tiket sendiri, dan mengubah kunci akses hanya dilakukan atas permintaan jelas dari Anda.
- Asisten harus berhenti dan memberi tahu Anda bila tiketnya dicabut atau diambil asisten lain, atau bila perlu mengubah file di luar batas.
- Panduan ini dibuat dari pembacaan kode RAKIT versi 3.3.5 dan belum diuji di server sungguhan. Versi lain bisa berperilaku berbeda.
