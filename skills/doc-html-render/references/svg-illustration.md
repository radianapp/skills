# Panduan Ilustrasi SVG (Animasi)

Baca saat dokumen butuh ilustrasi: alur proses, siklus status, perbandingan konsep,
atau gambaran arsitektur sederhana untuk pembaca non-teknis.

## Kapan memakai apa

| Kebutuhan | Pakai | Alasan |
|---|---|---|
| Ilustrasi konsep, alur, siklus status, highlight urutan | **SVG animasi** (file `.svg`) | Menarik perhatian ke urutan/arah; tetap tajam di semua ukuran |
| Diagram teknis yang sering berubah (C4, ERD, sequence) | **Mermaid** di Markdown | Mudah di-diff dan diperbarui; dirender ke SVG oleh renderer bila `mmdc` ada |
| Data angka (tren, perbandingan) | Tabel, atau grafik dari data nyata | Animasi tidak menambah informasi pada angka |
| Screenshot UI | PNG/WebP | Foto layar bukan vektor |

Animasi harus membawa makna (arah aliran, urutan, status aktif). Jika tanpa animasi
pesannya sama, buat SVG statis.

## Lokasi dan cara menautkan

- Simpan di samping dokumen: `docs/<jenis>/img/<slug-dokumen>-<nama>.svg`.
- Tautkan dari Markdown: `![Alur persetujuan cuti](img/cuti-alur-persetujuan.svg)`.
- Teks alt wajib dan menjelaskan isi, karena dipakai sebagai label aksesibilitas.
- Renderer meng-inline SVG ke HTML, sehingga warna tema dan animasi ikut berjalan
  dan file tetap mandiri.

## Aturan teknis

1. **`viewBox` tanpa `width`/`height` tetap**, agar responsif.
2. **Warna dari variabel tema dengan fallback**: `fill: var(--accent, #2563eb)`,
   teks `var(--fg, #1f2328)`, latar node `var(--bg-soft, #f6f7f9)`, garis
   `var(--border, #d8dde3)`. Dengan begitu SVG otomatis cocok untuk tema terang,
   gelap, dan tema organisasi (mis. `dasa-ui-v2`). Tulis warna di `<style>` atau
   atribut `style`, bukan atribut `fill="var(...)"` (atribut presentasi tidak
   mendukung `var()`).
3. **Prefix semua class, id, dan nama `@keyframes`** dengan nama file
   (`alur-node`, `alur-arrow`, `@keyframes alur-flow`). SVG di-inline ke halaman yang
   sama; tanpa prefix, gaya dua ilustrasi bisa saling menimpa.
4. **Animasi dengan CSS, bukan SMIL** (`<animate>`). CSS bisa dihentikan oleh
   `prefers-reduced-motion` dan saat cetak; SMIL tidak.
5. **Hormati `prefers-reduced-motion`** di dalam SVG:
   `@media (prefers-reduced-motion: reduce) { .alur-link { animation: none; } }`.
6. **Animasi halus**: durasi 1–6 detik, maksimal 2–3 elemen bergerak, gerakan
   kecil (dash berjalan, denyut, fade). Hindari kedip cepat (> 3 kali per detik).
7. **Aksesibilitas**: `role="img"`, `<title>` dan `<desc>` dengan
   `aria-labelledby`.
8. **Aman dan mandiri**: tanpa `<script>`, event handler, font, atau gambar
   eksternal. Renderer membuang script dan event handler.
9. **Ukuran file** sebaiknya < 30 KB; sederhanakan path bila lebih besar.
10. **Cetak**: renderer mematikan animasi saat print, jadi pastikan keadaan awal
    SVG sudah informatif tanpa animasi.

## Kerangka siap pakai

Contoh lengkap: `assets/examples/alur-animasi.svg` (alur 5 langkah, garis
penghubung bergerak, node aktif berdenyut). Salin, ganti prefix `alur-`, label,
dan jumlah node.

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 120" role="img" aria-labelledby="x-title x-desc">
  <title id="x-title">Judul singkat</title>
  <desc id="x-desc">Penjelasan isi ilustrasi dalam satu kalimat.</desc>
  <style>
    .x-node { fill: var(--bg-soft, #f6f7f9); stroke: var(--border, #d8dde3); }
    .x-link { stroke: var(--accent, #2563eb); stroke-dasharray: 6 6; animation: x-flow 1.2s linear infinite; }
    .x-text { fill: var(--fg, #1f2328); font: 600 14px var(--font-ui, system-ui, sans-serif); text-anchor: middle; }
    @keyframes x-flow { to { stroke-dashoffset: -12; } }
    @media (prefers-reduced-motion: reduce) { .x-link { animation: none; } }
  </style>
  <rect class="x-node" x="10" y="30" width="120" height="60" rx="10"/>
  <rect class="x-node" x="270" y="30" width="120" height="60" rx="10"/>
  <path class="x-link" d="M130 60 H270"/>
  <text class="x-text" x="70" y="65">Mulai</text>
  <text class="x-text" x="330" y="65">Selesai</text>
</svg>
```

## Checklist

- [ ] Animasi membawa makna (arah, urutan, status)
- [ ] `viewBox`, `<title>`, `<desc>`, alt text di Markdown
- [ ] Warna memakai variabel tema dengan fallback
- [ ] Class, id, dan keyframes ber-prefix unik
- [ ] Animasi CSS + `prefers-reduced-motion`
- [ ] Tanpa script dan sumber eksternal
- [ ] Tampil baik di tema terang, gelap, dan saat dicetak
