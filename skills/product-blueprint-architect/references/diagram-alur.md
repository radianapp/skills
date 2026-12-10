# Diagram Alur Interaktif (opsional)

Untuk menyamakan persepsi alur sistem sebelum spesifikasi dikunci. Satu berkas HTML
mandiri (tanpa CDN, tanpa konten aktif dari sumber luar): `docs/10-WORKFLOW-DIAGRAM.html`.
Ikuti aturan ilustrasi di `doc-html-render/references/svg-illustration.md` bila ada;
bila project punya gaya visual (`.doc-html-render.yaml`), pakai itu.

## Isi

- **Zona logis** sebagai pita atau grup, mis. Discovery, Processing, Storage/Serving,
  User Interaction. Nama zona mengikuti domain produk.
- **Aktor**: bedakan deterministik (kode biasa) dan AI dengan bentuk atau warna beda
  plus legenda; jangan hanya mengandalkan warna (aksesibilitas).
- **Node** dapat diklik. Klik menampilkan panel keterangan: aktor, masukan, keluaran,
  dan keputusan atau ADR terkait.
- **Panel keterangan** di sisi kanan, `position: sticky`, agar penjelasan terlihat tanpa
  scroll. Di layar sempit pindah ke bawah diagram.
- **Animasi** aliran data ringan; hormati `prefers-reduced-motion`.
- **Tema** terang sebagai default, toggle ke gelap (simpan di `localStorage` dengan
  try/catch). Tombol cetak.

## Verifikasi

- Buka di browser dan klik tiap node; semua keterangan terisi.
- Tidak ada teks terpotong pada lebar 360 px dan 1280 px.
- Jumlah node dan nama aktor sama dengan dokumen PRD dan ADR. Jika alur direvisi,
  perbarui diagram dan dokumen yang terdampak bersama-sama.
- Bila belum dibuka secara visual, katakan itu di ringkasan.
