---
name: meta-agent-memory
source_hash: 3cc0179f5efb
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini mengatur cara asisten AI mengingat fakta dan keputusan penting dari satu pekerjaan ke pekerjaan berikutnya. Isinya aturan kapan mencatat, kapan mencari catatan lama, dan bagaimana menjaga catatan tetap benar dan aman.

## Untuk apa
Asisten AI biasanya lupa semuanya saat sesi kerja baru dimulai. Skill ini membuat asisten punya "buku catatan" bersama yang rapi.

Isi catatan hanya hal yang sudah terjadi atau sudah diputuskan. Misalnya: "Server uji memakai pintu nomor 5433." Cara mengerjakan sesuatu tidak masuk catatan. Itu tempatnya di skill lain.

Skill ini juga menjaga catatan agar tidak kacau:
- Satu catatan berisi satu fakta singkat.
- Setiap catatan punya asal-usul (siapa yang bilang, kapan).
- Catatan yang mungkin berubah diberi tanggal kedaluwarsa.
- Catatan yang sudah diganti tidak dihapus diam-diam. Catatan itu ditandai pensiun.

## Dipakai di mana
- Saat Anda berkata "ingat ini", "catat ini", atau "lupakan ini" kepada asisten AI.
- Saat satu asisten menyerahkan pekerjaan ke asisten lain.
- Saat asisten perlu tahu keputusan lama sebelum mulai bekerja.
- Saat catatan terasa usang atau saling bertentangan.
- Saat merancang atau memakai memori di sistem Nakhoda atau Lead Agent.

## Siapa yang memakai
Peran yang tercantum di skill: Lead Agent, developer, dan arsitek. Staf dan manajer ikut terlibat sebagai pemberi persetujuan. Mereka menentukan mana catatan yang boleh dianggap benar.

## Contoh kasus
Dina adalah manajer proyek penagihan. Ia berkata kepada asisten, "Ingat, server uji kita memakai database di port 5433."

Asisten mencatatnya langsung sebagai fakta yang sah, karena Dina sendiri yang menyatakannya. Asisten menyimpan kutipan kalimat Dina sebagai bukti. Karena angka itu bisa berubah, asisten juga memberi tanggal kedaluwarsa.

Dua minggu kemudian, asisten lain membuka proyek yang sama. Ia mencari catatan lama dan langsung tahu port-nya. Ia tidak perlu bertanya ulang.

Lalu Dina berkata port-nya pindah ke 5434. Asisten membuat catatan baru yang menggantikan yang lama. Catatan lama tidak dihapus, hanya ditandai sudah pensiun.

## Mengapa perlu
- **Hemat waktu dan biaya.** Asisten cukup membaca beberapa catatan yang relevan, bukan seluruh riwayat kerja.
- **Aman.** Kata sandi, kunci akses, nomor kartu, dan data pribadi yang sensitif tidak boleh disimpan. Alat pencatat menolak isi yang tampak seperti rahasia.
- **Bisa dipercaya.** Tebakan asisten tidak dianggap fakta. Catatan yang bukan berasal dari ucapan Anda langsung harus menunggu persetujuan.
- **Bisa diperiksa.** Setiap catatan punya sumber dan riwayat.
- **Tidak tercampur.** Catatan proyek A tidak ikut terbaca di proyek B. Ini penting bila Anda melayani banyak klien.

## Bekerja bersama skill lain
- **doc-project-status:** menyimpan kondisi dan progres proyek terkini. Memori hanya untuk fakta yang tahan lama.
- **arch-adr:** mencatat keputusan arsitektur besar. Memori hanya menyimpan penunjuknya.
- **meta-ai-token-strategy:** mengatur anggaran bacaan agar asisten tidak memuat terlalu banyak.
- **meta-developer-profile:** menyimpan kebiasaan dan preferensi pemilik proyek. Itu bukan tugas memori.
- **doc-html-render:** opsional, untuk membuat tampilan dokumen yang rapi.
- **tool-rakit-ask-human:** dipakai di proyek RAKIT untuk bertanya ke Anda saat dua catatan saling bertentangan.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Fakta atau keputusan yang ingin diingat.
- Pertanyaan yang butuh konteks dari pekerjaan lama.
- Folder `memory/` di proyek. Bila sistem Nakhoda tersedia, asisten memakai sistem itu.

**Yang didapat**
- Catatan memori yang rapi: ada sumber, ada status, ada tanggal kedaluwarsa bila perlu.
- Daftar catatan relevan untuk sesi yang sedang berjalan.
- Catatan serah terima antar asisten.
- Laporan singkat: apa yang disimpan, apa yang sengaja tidak disimpan, dan apa yang diabaikan.

## Tips dan batasan
- Katakan dengan jelas "ingat ini" bila Anda ingin sesuatu dicatat. Dengan begitu catatan langsung sah.
- Tinjau catatan yang menunggu persetujuan secara berkala. Catatan yang menunggu lebih dari 30 hari akan ditandai.
- Skill ini tidak cocok untuk menyimpan cara kerja atau prosedur, riwayat kode, atau status proyek harian. Tempat masing-masing sudah ada di skill lain.
- Pencarian di mode file hanya mencocokkan kata, bukan makna. Fitur Nakhoda belum diuji karena sistem penyimpanannya belum ada.
