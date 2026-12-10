# Komponen Dasa UI v3

Kelas di bawah diverifikasi dari `v3/styles.css` (satu berkas zero-build) dan markup
`style-guide.html`/`showcase.html` v3, bukan dari render browser. Kelas yang tidak tercantum
tidak ada di v3; jangan menebak. Lihat juga "Celah v3" di `SKILL.md`.

## 1. Tombol

`.btn` + satu varian. Bentuk pill; saat `:active` berubah ke radius kecil (shape morph).

| Kelas | Fungsi |
|---|---|
| `btn--primary` | Aksi utama biru (warna seed palet) |
| `btn--cta` | Aksi sorotan oranye (warna aksen); satu per layar |
| `btn--tonal` | Sekunder berlatar `primary-container` |
| `btn--outline` | Sekunder berborder |
| `btn--ghost` | Tersier tanpa latar (mis. tombol tutup) |
| `btn--danger` | Aksi destruktif merah (ada di v3) |
| `btn--sm` / `btn--lg` | Ukuran 32px / 48px (default 40px) |

Tombol ikon: `.icon-btn` (34px, bulat, `aria-pressed` didukung) dengan `aria-label`.

**Split button** (aksi utama + menu):

```html
<div class="split-btn">
  <button type="button" class="btn btn--tonal split-btn__main">Simpan Draft</button>
  <button type="button" class="btn btn--tonal split-btn__toggle" aria-label="Opsi lainnya">▾</button>
  <div class="split-btn__menu">
    <button type="button" class="menu-item">Publikasikan</button>
  </div>
</div>
```

`dasa-ui.js` membuka/menutup `.split-btn__menu` lewat kelas `is-open` (klik di luar menutup).
Menu tidak punya navigasi keyboard panah; beri `aria-expanded` sendiri bila perlu.

## 2. Kartu, badge, tipografi

- `.card` (radius besar, border tipis, tanpa hover), `.card--tonal` (latar `surface-low`, tanpa
  border), `.card--accent` (gradasi `primary-container`). Kartu statis tidak boleh punya
  efek hover mengembang.
- `.badge` + `badge--primary | --success | --warning | --danger | --neutral`.
- Utilitas teks: `.muted` (warna `--color-muted`), `.mono` (font monospace).
- Heading `h1`-`h4` otomatis memakai `--font-display` dan `--color-heading`.

## 3. Layout dan utilitas

| Kelas | Fungsi |
|---|---|
| `.container` | Lebar maks 1240px, padding token |
| `.grid-2` / `.grid-3` / `.grid-4` | Grid sama lebar; turun ke 2 kolom ≤ 960px, 1 kolom ≤ 680px |
| `.bento-grid` + `.bento-span-4/5/7/8` | Grid 12 kolom; semua span jadi 12 kolom ≤ 860px |
| `.stack-sm` / `.stack-md` | Kolom flex dengan jarak 10px / 16px |
| `.row-between` | Baris flex, spasi antar ujung, boleh wrap |
| `.hero`, `.hero__title`, `.hero__desc`, `.hero__actions` | Blok hero landing |
| `.site-footer`, `.footer-links` | Footer |
| `.view-section` + `.is-active` | Satu tampilan aktif (SPA kecil); fade-in |
| `.dash-header`, `.kpi-card`, `.kpi-card__value`, `.chart-wrap` | Header dashboard, kartu KPI, kontainer grafik (tinggi 270px) |

Spasi memakai token `--sp-1`...`--sp-7` (dikali `--density-factor`), bukan angka piksel.

## 4. Tabel

```html
<div class="table-wrap">
  <table class="dasa-table">
    <thead><tr><th>Nama</th><th>Status</th></tr></thead>
    <tbody><tr><td>…</td><td><span class="badge badge--success">Aktif</span></td></tr></tbody>
  </table>
</div>
```

`.table-wrap` memberi `overflow-x: auto`; `.dasa-table` tidak. Header `th` bergaya
`cursor: pointer` (siap diurutkan), jadi hanya jadikan klik-urut bila memang diimplementasikan.
Baris punya hover; beri `cursor`/aksi hanya bila baris memang bisa diklik. Tidak ada kelas
pagination, empty state, atau skeleton: bangun dengan `.card--tonal` + `.muted` dan token.

## 5. Form

Lihat `forms.md`. Ringkas: `.field` > `.field__label` + `.input`/`.textarea`/`.select` +
`.field__hint`/`.field__error`; `.switch` untuk toggle; `.otp-row` > `.otp-input`.

## 6. Navigasi dan tab

- Bar atas: `.showcase-bar` > `.showcase-bar__inner`, merek `.brand-mark` (`.brand-mark__logo`,
  `.version-pill`), navigasi `.template-nav` > `.template-nav__btn` (`aria-current="page"` untuk
  halaman aktif), kontrol `.theme-controls` (`.select-chip`, `.icon-btn`). Namanya berasal dari
  showcase tetapi dipakai sebagai top bar aplikasi.
- Sub-tab: `.sub-tabs` > `button.sub-tab` (+ `is-active`). Hanya gaya; **tidak ada** JS bawaan.
  Aplikasi harus mengatur `role="tablist"`/`role="tab"`/`aria-selected`/`aria-controls`, `hidden`
  pada panel nonaktif, dan panah keyboard sendiri.
- Tidak ada sidebar/app shell, breadcrumb, atau pagination di v3.

## 7. Modal

```html
<div class="modal-backdrop" id="hapus-modal" role="dialog" aria-modal="true" aria-labelledby="hapus-judul">
  <div class="modal-box stack-md">
    <div class="row-between">
      <h3 id="hapus-judul">Hapus produk?</h3>
      <button type="button" class="btn btn--ghost btn--sm" data-close aria-label="Tutup">✕</button>
    </div>
    <p class="muted">Tindakan ini tidak bisa dibatalkan.</p>
    <div class="row-between">
      <button type="button" class="btn btn--outline" data-close>Batal</button>
      <form method="post" action="…">{% csrf_token %}<button class="btn btn--danger">Hapus</button></form>
    </div>
  </div>
</div>
```

Buka/tutup = toggle kelas `is-open` pada `.modal-backdrop` oleh JS aplikasi
(`el.classList.add('is-open')`). v3 **tidak** menyediakan `data-modal-open`, `DasaUI.openModal`,
focus trap, Esc, atau penguncian scroll: tambahkan di JS aplikasi (fokus ke dialog saat buka,
kembalikan fokus ke pemicu saat tutup, Esc menutup). Alternatif: `<dialog>` native +
`showModal()` yang sudah memberi focus trap dan Esc, dengan `.modal-box` sebagai isinya.

## 8. Toast

`DasaUI.toast(pesan, durasiMs = 2800)`: teks polos, **tanpa tipe** (tidak ada success/danger/warning)
dan **tanpa judul**. Untuk pesan gagal yang harus bertahan, gunakan alert inline buatan aplikasi
(token `--color-danger-bg` + `--color-danger`), bukan toast. Kontainer `#toastStack` dibuat otomatis
dengan `aria-live="polite"`.

## 9. Palet dan token

Warna: `--color-primary`, `-primary-hover`, `-primary-container`, `-on-primary`,
`-on-primary-container`, `-secondary`, `-secondary-hover`, `-secondary-text`,
`-secondary-container`, `-bg`, `-surface`, `-surface-low`, `-surface-high`, `-border`,
`-border-strong`, `-ink`, `-heading`, `-muted`, `-success(-bg)`, `-warning(-bg)`, `-danger(-bg)`.
Bentuk: `--radius-xs|sm|md|lg|xl|pill`. Gerak: `--spring-fast`, `--spring-expressive`,
`--dur-fast|med|slow`. Bayangan: `--shadow-xs|sm|md|float`. Font: `--font-display` (Plus Jakarta
Sans), `--font-body` (Inter), `--font-mono` (JetBrains Mono).

Warna brand **ikut berubah** mengikuti `data-palette` (hue seed), berbeda dari v2 yang
menjaga brand tetap. Teks oranye kecil memakai `--color-secondary-text`.

## 10. Ikon

v3 tidak membawa sprite `icons.svg`. Pakai SVG inline (`stroke="currentColor"`,
`aria-hidden="true"`) atau set ikon proyek; tombol ikon wajib `aria-label`.
