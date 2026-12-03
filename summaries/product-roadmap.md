---
name: product-roadmap
source_hash: b5e09217997e
generated: 2026-12-02
model: "default CLI"
---

## Singkatnya
Skill ini membantu menyusun usulan peta jalan produk: apa yang sedang dikerjakan, apa yang berikutnya, dan apa yang ditunda. Hasilnya berupa draf yang baru berlaku setelah pemilik produk menyetujuinya.

## Untuk apa
Tim produk perlu tahu ke mana produk bergerak. Skill ini merangkumnya dalam empat kelompok:

- **Now**: sedang atau akan segera dikerjakan.
- **Next**: dikerjakan dalam satu sampai dua rilis berikutnya.
- **Later**: ide yang sudah dicek, tapi belum jadi prioritas.
- **Parked**: sengaja ditunda, dengan alasan yang jelas.

Skill ini tidak memakai tanggal pasti. Alasannya, tanggal mudah meleset dan jadi janji yang sulit ditepati. Kalau organisasi butuh tanggal, boleh dicantumkan sebagai target kuartal di catatan.

Skill ini membaca dokumen kebutuhan produk (PRD), daftar tugas pengguna (user story), catatan keputusan teknis (ADR), dan riwayat perubahan kerja bila ada. Ia lalu membandingkan semuanya dengan roadmap yang sedang berlaku.

## Dipakai di mana
- Saat rapat tinjauan roadmap bulanan.
- Setelah dokumen kebutuhan produk (PRD) baru disetujui.
- Saat tim bertanya, "Apa yang sedang dan akan dikerjakan?"
- Saat menyusun prioritas fitur.
- Saat roadmap belum ada dan perlu dibuat pertama kali.

## Siapa yang memakai
Pengelola produk (product manager) dan pemilik produk (product owner). Mereka bisa meminta bantuan AI dengan kalimat seperti "review roadmap bulan ini". Staf dan manajer lain cukup membaca hasilnya.

Keputusan prioritas tetap di tangan pemilik produk. Skill ini hanya menyiapkan usulan.

## Contoh kasus
Bu Rina adalah pemilik produk aplikasi pengajuan cuti. Awal bulan ia menyetujui dokumen kebutuhan fitur "pengingat tagihan". Ia ingin tahu apa dampaknya pada roadmap.

Ia meminta AI untuk meninjau roadmap. AI membaca semua dokumen kebutuhan, status tugas, dan roadmap lama. Lalu AI menulis draf baru. Fitur "laporan HR" dipindah dari Next ke Later, karena menunggu keputusan teknis yang belum selesai. "Pengingat tagihan" diusulkan masuk Next.

Setiap perpindahan ditulis lengkap dengan alasan satu kalimat. Bu Rina menyetujui dua perubahan dan menolak satu. Roadmap lama disimpan sebagai arsip. Roadmap baru hanya memuat dua perubahan yang ia setujui.

## Mengapa perlu
- Roadmap sering usang karena tidak ada yang sempat memperbaruinya.
- Setiap perpindahan punya alasan tertulis, jadi mudah disetujui atau ditolak per baris.
- Roadmap lama tidak tertimpa tanpa persetujuan. Salinannya selalu diarsipkan dulu.
- Urutan prioritas berdasar bukti dari dokumen, bukan angka karangan. Angka yang belum pasti diberi tanda asumsi.
- Jumlah item di "Now" dibatasi (biasanya maksimal tiga), supaya tim tetap fokus.

## Bekerja bersama skill lain
- **product-prd**: menulis dokumen kebutuhan produk (PRD) yang menjadi bahan utama roadmap.
- **product-user-story**: memecah PRD menjadi tugas pengguna (user story). Statusnya menunjukkan seberapa jauh pekerjaan berjalan.
- **doc-html-render**: mengubah draf roadmap menjadi halaman yang nyaman dibaca di browser, bila tersedia.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Folder berisi dokumen kebutuhan produk (PRD).
- Daftar tugas pengguna (user story) dan catatan keputusan teknis (ADR).
- Roadmap yang berlaku sekarang (boleh belum ada).
- Riwayat perubahan kerja (opsional).

**Yang didapat**
- Draf roadmap baru (ROADMAP.draft.md), plus tampilan halaman bila tersedia.
- Daftar perubahan beserta alasannya.
- Ringkasan keputusan yang perlu dijawab pemilik produk.
- Setelah disetujui: roadmap resmi yang diperbarui dan arsip versi lama.

## Tips dan batasan
- Tidak cocok untuk menulis dokumen kebutuhan produk atau user story. Gunakan skill lain untuk itu.
- Tidak cocok untuk jadwal bertanggal seperti diagram Gantt.
- Progres yang ditampilkan hanya perkiraan dari bukti yang ada, bukan angka pasti.
- Tanpa dokumen kebutuhan produk (PRD), item hanya bisa masuk "Later" dan ditandai "belum ada PRD".
