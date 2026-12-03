---
name: meta-developer-profile
source_hash: efed54856215
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini membuat asisten AI mengenal cara kerja Anda. Ia membaca catatan preferensi Anda lalu menyesuaikan jawabannya. Ia juga bisa membuat atau memperbarui catatan itu.

## Untuk apa
Setiap orang punya kebiasaan kerja sendiri. Ada yang suka alat tertentu. Ada yang suka jawaban singkat. Ada yang punya larangan tertentu.

Tanpa skill ini, asisten AI harus ditanya ulang di setiap sesi. Dengan skill ini, ia membaca satu file catatan (disebut "profil"). Isinya:
- peran dan fokus kerja,
- teknologi yang disukai,
- prinsip dalam merancang sistem,
- jenis dokumen yang biasa dibuat,
- gaya jawaban yang diinginkan,
- hal yang harus dihindari.

Skill ini juga bisa membuatkan file profil baru lewat tanya jawab singkat. Ia juga bisa memperbarui isinya bila Anda minta.

## Dipakai di mana
- Di awal sesi kerja yang berkaitan dengan pembuatan aplikasi, perancangan sistem, atau penulisan dokumen.
- Saat Anda berkata "ingat preferensi saya", "sesuaikan dengan gaya saya", atau "perbarui profil saya".
- Saat asisten harus memilih teknologi atau bentuk hasil, padahal Anda belum memberi petunjuk.

Profil bisa berupa catatan milik satu proyek atau tim. Bisa juga catatan pribadi yang berlaku di semua proyek.

## Siapa yang memakai
- Developer (pembuat aplikasi).
- Arsitek sistem.
- Pemilik produk.
- Agen pemimpin, yaitu AI pengatur yang membagi tugas ke AI pekerja lain.

## Contoh kasus
Dimas adalah pemilik produk di sebuah tim kecil. Setiap kali memakai asisten AI, ia harus mengulang bahwa timnya memakai Django dan HTMX. Ia juga harus mengulang bahwa dokumen ditulis dalam Bahasa Indonesia.

Suatu hari ia berkata, "Perbarui profil developer saya: stack utama sekarang Django + HTMX." Asisten mengubah bagian itu saja. Lalu ia menunjukkan isi sebelum dan sesudah, dan memperbarui tanggal perubahan.

Sesi berikutnya, Dimas langsung meminta contoh kode. Asisten memakai Django dan HTMX tanpa bertanya lagi.

## Mengapa perlu
- Jawaban konsisten dengan cara kerja Anda.
- Anda tidak perlu mengulang penjelasan yang sama.
- Data pribadi tetap aman. Skill ini tidak menyimpan rahasia, kontak, gaji, kesehatan, agama, politik, atau informasi keluarga.
- Asisten tidak mengarang. Ia hanya memakai yang Anda nyatakan sendiri.
- Profil yang sudah lebih dari 12 bulan ditandai usang. Asisten akan mengingatkan dan mencocokkan dulu dengan kondisi proyek.

## Bekerja bersama skill lain
- **agent-ask-human**: dipakai untuk bertanya jawab dengan Anda saat membuat profil. Tiap putaran maksimal 4 pertanyaan.
- **meta-agent-memory**: menyimpan fakta proyek yang tahan lama. Profil tidak dipakai untuk itu.
- **meta-ai-token-strategy**: bila ada pilihan model AI di proyek, aturan proyek yang menang atas profil.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- File profil, bila sudah ada. Lokasinya `docs/DEVELOPER-PROFILE.md` di proyek atau `~/.agents/developer-profile.md` untuk pribadi.
- Pernyataan Anda sendiri saat membuat atau mengubah profil.

**Yang didapat**
- Jawaban dan keputusan yang selaras dengan profil Anda.
- File profil baru atau yang sudah diperbarui.
- Ringkasan singkat profil (maksimal 12 baris) untuk diteruskan ke AI lain.

## Tips dan batasan
- Profil hanya catatan preferensi. Permintaan Anda saat ini dan aturan proyek selalu lebih diutamakan.
- Jangan menaruh sandi, nomor telepon, email, atau data pribadi lain di profil. Pemeriksa otomatis bisa meleset, jadi tetap periksa sendiri.
- Skill ini tidak cocok untuk mencatat keputusan proyek atau riwayat pekerjaan. Itu tugas skill memori.
- Tidak cocok bila Anda hanya butuh jawaban sekali pakai. Cukup sebutkan di permintaan.
