---
name: sec-threat-model
source_hash: 9a3d601feec0
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini membantu tim mencari celah keamanan sebuah fitur baru saat masih dalam tahap rancangan. Hasilnya adalah daftar ancaman beserta cara menutupnya, dan keputusan tentang risiko yang tersisa dipegang manusia.

## Untuk apa
Memperbaiki masalah keamanan sebelum fitur dibuat jauh lebih murah daripada sesudahnya. Skill ini memandu pembuatan "model ancaman" yang ringan. Satu sesi cukup untuk menyelesaikannya.

Langkahnya:
- Tentukan apa saja yang ikut diperiksa.
- Catat hal berharga yang harus dilindungi, misalnya data pribadi atau dokumen identitas.
- Catat siapa saja yang bisa berinteraksi dengan sistem, termasuk pengguna nakal dan orang dalam.
- Telusuri apa yang bisa salah, memakai enam jenis ancaman: menyamar, mengubah data, menyangkal perbuatan, membocorkan data, membuat layanan lumpuh, dan mengambil hak yang bukan miliknya.
- Beri nilai tiap ancaman dari kemungkinan terjadi dan besar dampaknya.
- Tentukan tindakan penutup yang bisa dibuktikan lewat pengujian.
- Serahkan risiko yang tersisa kepada manusia untuk diputuskan.

## Dipakai di mana
Dipakai pada tahap desain, sebelum rancangan disetujui. Cocok untuk fitur yang menyentuh:
- login dan hak akses,
- pembayaran,
- data pribadi,
- unggah berkas,
- sambungan ke pihak ketiga,
- layanan yang terbuka untuk umum,
- peran atau batas akses yang baru.

Skill ini juga dipakai saat seseorang bertanya, "Apa yang bisa salah dari sisi keamanan?"

## Siapa yang memakai
- Petugas keamanan.
- Perancang sistem (arsitek).
- Pengembang.

Manajer dan pemilik sistem ikut berperan sebagai pengambil keputusan atas risiko yang tersisa.

## Contoh kasus
Sebuah perusahaan akan merilis fitur unggah foto KTP oleh pelanggan bulan depan. Desainnya sudah ada, tetapi belum disetujui.

Tim meminta skill ini bekerja. Ia menggambar alur data dari pelanggan sampai penyimpanan. Ia mencatat KTP sebagai hal paling berharga. Lalu ia menelusuri apa yang bisa salah. Misalnya, orang tanpa akun mengunggah berkas sangat besar berulang kali sampai penyimpanan penuh. Contoh lain, data KTP bocor lewat catatan kesalahan.

Tiap ancaman diberi nilai. Untuk yang berat, skill menulis penangkalnya dan cara mengujinya. Contohnya, "unggahan di atas batas ukuran ditolak, dan ada tes yang membuktikannya."

Risiko yang tersisa diajukan kepada pemilik sistem. Pemilik memutuskan menerima atau menanganinya. Keputusannya dicatat dengan nama dan tanggal.

## Mengapa perlu
- Masalah ditemukan saat rancangan masih mudah diubah.
- Setiap ancaman punya tindakan yang jelas, bukan sekadar daftar kekhawatiran.
- Penangkal harus bisa diuji, bukan sekadar slogan seperti "pakai enkripsi".
- Keputusan menerima risiko selalu ada pada manusia dan tercatat. Asisten AI hanya mengusulkan.
- Skill tidak pernah menyatakan sebuah fitur "aman". Hasil terbaiknya adalah tidak ada ancaman yang diketahui tanpa penangkal atau keputusan.

## Bekerja bersama skill lain
- **arch-design:** menyediakan rancangan sebagai bahan analisis.
- **product-prd:** alternatif bahan analisis. Dari sini kebutuhan fitur dibaca. Skill ini juga menghubungkan ancaman ke nomor kebutuhan.
- **sec-baseline:** memberi daftar periksa keamanan dasar. Skill ini dipakai sendiri untuk perubahan kecil.
- **arch-adr:** mencatat keputusan jika penangkal mengubah arsitektur.
- **qa-quality-gate:** memeriksa kesiapan sebelum rilis.
- **doc-html-render:** mengubah dokumen akhir menjadi halaman yang mudah dibaca dan dibagikan.

## Bahan masuk dan hasil
**Yang perlu disiapkan:**
- Dokumen rancangan atau PRD (dokumen kebutuhan) fitur.
- Gambar atau uraian susunan sistem.
- Daftar data yang akan diproses.
- Waktu untuk menjawab pertanyaan, misalnya siapa yang boleh mengakses data dan berapa lama disimpan.

**Yang didapat:**
- Dokumen model ancaman: aset, batas kepercayaan, tabel ancaman, penangkal, dan risiko tersisa.
- Daftar kebutuhan keamanan baru yang diturunkan dari analisis.
- Ringkasan serah terima: jumlah ancaman, yang prioritas tinggi dan masih terbuka, serta risiko yang menunggu keputusan.

## Tips dan batasan
- Skill ini bekerja dari rancangan. Ia tidak memeriksa kode dan tidak menemukan celah teknis.
- Tidak cocok untuk perubahan kecil tanpa pemicu di atas. Pakai sec-baseline saja.
- Tidak menggantikan uji penetrasi (simulasi serangan oleh ahli) atau audit kepatuhan.
- Skill masih berstatus draf dan belum diuji bersama agen sungguhan. Hasilnya perlu ditinjau manusia.
- Tinjau ulang model ini setiap kali rancangan atau data yang diolah berubah.
