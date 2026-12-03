---
name: arch-adr
source_hash: e0a50770cfdd
generated: 2026-12-02
model: "default CLI"
---

## Singkatnya
Skill ini membantu tim mencatat satu keputusan teknis penting secara rapi. Isinya: kenapa keputusan itu perlu dibuat, pilihan apa yang ditimbang, mana yang dipilih, dan apa akibatnya.

## Untuk apa
Dalam proyek, sering ada keputusan besar yang sulit dibatalkan. Contohnya memilih jenis penyimpanan data atau cara dua sistem saling bicara. Beberapa bulan kemudian, orang lupa alasannya. Orang baru pun bingung kenapa dulu memilih itu.

Skill ini membuat catatan keputusan yang disebut ADR (Architecture Decision Record, atau "catatan keputusan arsitektur"). Catatan ini seperti ingatan tim. Orang baru bisa memahami alasan keputusan tanpa harus bertanya.

Setiap catatan berisi:
- latar masalah,
- hal-hal yang dijadikan pertimbangan,
- minimal dua pilihan nyata beserta kelebihan dan kekurangannya,
- tabel perbandingan,
- keputusan yang diambil,
- akibat dari keputusan itu,
- cara memastikan keputusan tetap dijalankan.

## Dipakai di mana
Dipakai saat sebuah keputusan teknis:
- mahal kalau harus dibalik,
- berdampak ke lebih dari satu bagian sistem atau tim,
- mungkin dipertanyakan lagi nanti,
- mengorbankan satu hal demi hal lain, misalnya kecepatan dengan mengurangi ketelitian.

Skill ini juga dipakai untuk memperbarui status catatan lama atau menggantinya dengan keputusan baru. Pemicunya biasanya permintaan seperti "buat ADR", "catat keputusan arsitektur", atau "kenapa kita pilih X".

## Siapa yang memakai
Pemakai utamanya arsitek dan developer. Manajer dan pemilik produk ikut berperan sebagai pembuat keputusan. Orang yang berwenang itulah yang menentukan pilihan akhir, bukan AI.

## Contoh kasus
Sebuah tim aplikasi harus memilih cara mengirim notifikasi ke pelanggan. Pilihannya ada dua: layanan antrean A atau layanan antrean B. Developer meminta skill ini membuat catatan keputusan.

Skill membaca aturan proyek dan catatan lama lebih dulu. Lalu skill menulis masalahnya sebagai pertanyaan, yaitu bagaimana mengirim notifikasi dengan andal saat beban puncak. Skill menyusun pertimbangan, menilai kedua pilihan, dan membuat tabel perbandingan. Karena manajer belum memutuskan, catatan berstatus "Proposed" (usulan). Isinya rekomendasi beserta alasannya, dan tertulis bahwa keputusan menunggu manajer.

Setelah manajer memilih, catatan yang sama diubah menjadi "Accepted" (disetujui). Alasan manajer ditulis, dan riwayat perubahan dicatat. Hasilnya, enam bulan kemudian siapa pun bisa membaca kenapa pilihan itu diambil.

## Mengapa perlu
- Alasan keputusan tidak hilang saat orang berganti.
- Perdebatan lama tidak terulang, karena jawabannya sudah tertulis.
- Perbandingan jadi adil, karena setiap kelebihan dan kekurangan dikaitkan dengan pertimbangan yang jelas.
- Keputusan yang sudah disetujui tidak diubah diam-diam. Jika berubah, dibuat catatan baru yang menggantikan, dan yang lama tetap tersimpan sebagai riwayat.
- Klaim harus disertai bukti, misalnya dokumen resmi atau pengalaman insiden, bukan sekadar pendapat.

## Bekerja bersama skill lain
- **product-prd**: memberi kebutuhan dan batasan produk sebagai bahan pertimbangan (opsional).
- **arch-design**: memberi gambaran rancangan sistem dan daftar keputusan yang perlu dicatat. Skill ini tidak membuat rancangan sistem utuh, itu tugas arch-design.
- **doc-html-render**: mengubah catatan menjadi halaman yang mudah dibaca dan dibagikan, bila tersedia.
- **dev-ai-assisted-workflow**: tahap lanjutan, yaitu mulai membangun setelah keputusan tercatat.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Judul atau pertanyaan keputusan.
- Konteks, misalnya dokumen kebutuhan produk, rancangan, atau batasan.
- Pilihan kandidat, bila sudah ada.
- Nama orang yang berwenang memutuskan.

**Yang didapat**
- Satu berkas catatan keputusan bernomor.
- Daftar (indeks) semua keputusan beserta statusnya.
- Tampilan halaman web dari catatan itu, bila tersedia.
- Ringkasan serah terima: lokasi berkas, status, dan maksimal tiga hal yang masih perlu diputuskan.

## Tips dan batasan
- Tidak cocok untuk keputusan kecil yang mudah dibalik atau sudah diatur aturan proyek. Untuk keputusan yang agak ragu, tersedia versi ringkas ("Lite").
- Tidak cocok untuk dokumen rancangan sistem yang lengkap. Pakai arch-design. Skill ini juga bukan untuk menulis dokumen kebutuhan produk.
- Skill ini tidak memutuskan atas nama pembuat keputusan. Ia hanya memberi rekomendasi.
- Catatan yang sudah disetujui tidak boleh diedit isinya. Hanya salah ketik atau tautan rusak yang boleh diperbaiki. Perubahan makna harus lewat catatan baru yang menggantikan.
