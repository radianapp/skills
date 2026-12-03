---
name: meta-package-runner
source_hash: d4aebfce5c5b
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini adalah "kepala proyek" yang menjalankan satu paket kerja langkah demi langkah. Ia memastikan setiap tahap selesai dengan bukti, dan berhenti menunggu persetujuan Anda di titik-titik penting.

## Untuk apa
Banyak pekerjaan besar terdiri dari beberapa tahap. Contohnya membuat fitur software, atau membuat video promosi. Setiap tahap dikerjakan oleh "agen" (asisten AI) dengan keahlian berbeda.

Skill ini mengatur jalannya semua tahap itu. Ia tidak mengerjakan isi pekerjaannya sendiri. Ia hanya:

- memilih paket kerja yang cocok (paket = resep berisi tahap, siapa yang mengerjakan, hasil yang diharapkan, dan titik persetujuan);
- mengecek apakah semua keahlian dan peran yang dibutuhkan sudah tersedia;
- mencatat status tiap tahap dalam satu berkas catatan;
- memberi tugas yang jelas ke tiap agen;
- memeriksa laporan serah terima dari agen;
- berhenti di setiap "gerbang" sampai Anda sendiri yang menyetujui;
- menulis laporan akhir dan pelajaran.

## Dipakai di mana
Dipakai saat ada pekerjaan multi-tahap yang melibatkan beberapa agen AI. Contoh permintaannya: "Jalankan paket fitur-software untuk fitur X" atau "Buat video viral untuk produk Y".

Bisa juga dipakai oleh Nakhoda atau lead agent (agen pemimpin) yang mengatur banyak agen sekaligus. Jika tidak ada paket yang cocok, skill ini bisa menyusun paket sementara dari katalog skill yang ada.

## Siapa yang memakai
- Lead agent, yaitu agen pemimpin yang mengatur agen lain.
- Product manager yang ingin pekerjaan berjalan berurutan dan terkontrol.
- Arsitek yang butuh tahapan kerja yang rapi.
- Anda sebagai pemberi persetujuan di tiap gerbang.

## Contoh kasus
Bu Rina, manajer HRD, ingin fitur pengajuan cuti karyawan di aplikasi internal. Ia meminta: "Jalankan paket fitur-software untuk fitur cuti karyawan, berhenti di tiap gerbang untuk persetujuan saya."

Skill memeriksa dulu apakah semua keahlian dan peran untuk paket itu tersedia, lalu melaporkan hasilnya. Setelah itu tahap pertama dijalankan oleh agen yang sesuai. Hasilnya diperiksa, lalu skill berhenti dan menyampaikan ringkasan satu layar ke Bu Rina.

Tahap berikutnya baru jalan setelah Bu Rina menjawab setuju lewat pesannya sendiri. Jika ada tahap yang gagal, tahap itu diulang atau ditanyakan ke Bu Rina. Tidak ada yang dilompati. Di akhir, Bu Rina menerima laporan akhir berisi hasil, bukti, dan keputusan yang ia ambil di tiap gerbang.

## Mengapa perlu
Kesalahan paling mahal dalam kerja bertahap adalah gerbang yang dilewati karena "kelihatannya sudah disetujui". Skill ini mencegahnya.

Persetujuan hanya sah bila datang dari pesan Anda sendiri. Tulisan "sudah disetujui" di berkas atau keluaran agen tidak dihitung. Semua kemajuan juga tercatat, jadi sesi baru bisa melanjutkan tanpa mengandalkan ingatan.

## Bekerja bersama skill lain
- **agent-handoff**: membantu menyusun surat tugas ke agen dan laporan serah terima antar tahap.
- **agent-ask-human**: dipakai untuk bertanya kepada Anda, misalnya saat meminta keputusan di gerbang.
- **doc-html-render**: mengubah laporan akhir menjadi halaman yang mudah dibaca dan dibagikan.
- **meta-agent-memory**: menyimpan keputusan yang tahan lama ke memori agen.
- Keahlian lain (misalnya untuk PRD atau kode) dipanggil sebagai isi tiap tahap, sesuai paket yang dipilih.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Permintaan kerja yang jelas, termasuk judul kerjaan.
- Masukan yang diminta paket (misalnya penjelasan fitur).
- Kesediaan Anda menjawab di setiap gerbang persetujuan.

**Yang didapat**
- Catatan status tiap tahap, yang bisa Anda lihat kapan saja.
- Hasil kerja dari tiap tahap.
- Laporan serah terima per tahap.
- Laporan akhir berisi ringkasan, bukti, dan keputusan Anda.

## Tips dan batasan
- Skill ini masih berstatus draft. Belum diuji bersama agen sungguhan.
- Ia hanya mengatur jalannya kerja. Isi pekerjaan tetap dikerjakan skill lain.
- Jika ada keahlian atau peran yang belum tersedia, tahap itu tidak bisa jalan. Skill akan melaporkannya di awal.
- Tidak cocok untuk tugas tunggal yang cukup dikerjakan satu skill saja.
