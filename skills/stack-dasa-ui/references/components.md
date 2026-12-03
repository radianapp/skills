# Dasa UI v2: Komponen

Kelas di bawah diverifikasi terhadap `components.css`, `tokens.css`, dan `dasa-ui.js` v2
(2026-12-03); markup yang disusun dari aturan tersebut belum dirender di browser. Bagian yang
masih tidak jelas ditandai **cek sumber**: buka `ui.dasa.my.id/v2/style-guide.html` atau
`dasa-ui.js` sebelum dipakai.

## Daftar Isi
1. Tipografi & warna
2. Layout & utilitas
3. App shell & navigasi
4. Tombol, badge, kartu
5. Alert, toast, dialog
6. Tabs, accordion, dropdown, switch, pilihan
7. Tabel, pagination, list, media
8. Empty state, skeleton, avatar, tooltip
9. Ikon

## 1. Tipografi & Warna

| Peran | Font / token |
|---|---|
| Heading, tombol | `--font-display` (DM Sans, cadangan Segoe UI) |
| Navigasi, label UI | `--font-body` (DM Sans) |
| Paragraf panjang | `--font-copy` (Roboto) |

Kelas teks: `.text--h1` … `.text--h5`, `.text--body`, `.text--caption` (12px). Heading
cair: H1 26–36px, H2 20–26px, H3 17–20px; body 16px; label UI 14px.

Warna brand (tetap di semua tema): navy `#00092C` (teks), `#142B4F` (heading, nav aktif),
biru `#086AD8` (hover `#378CFF`), oranye `#FF5F00` (hover `#D94F00`), teks oranye kecil
`#C24100` (di tema gelap token ini menjadi `#FF5F00`). Status: `--color-success` `#1F9D6E`,
`--color-warning` `#C77700`, `--color-danger` `#CD201F`. Token adaptif: `--color-bg`,
`--color-surface`, `--color-surface-muted`, `--color-border`, `--color-text-primary`,
`--color-text-secondary`, `--color-heading`.

## 2. Layout & Utilitas

| Kelas | Fungsi |
|---|---|
| `.stack`, `.stack--sm`, `.stack--lg` | Tumpukan vertikal berjarak (`--stack-gap`) |
| `.cluster` | Baris horizontal yang membungkus (`--cluster-gap`) |
| `.grid`, `.grid--3` | Grid responsif |
| `.surface` | Permukaan/latar blok (bisa diberi `data-device`) |
| `.divider`, `.divider--vertical` | Pemisah |
| `.items-*`, `.justify-*`, `.flex-1`, `.flex-2`, `.flex-3`, `.flex-auto` | Utilitas flex |
| `.hide-mobile`, `.show-mobile` | Tampil/sembunyi per ukuran |
| `.text-center`, `.text-muted`, `.visually-hidden` | Utilitas teks dan aksesibilitas |

## 3. App Shell & Navigasi

| Kelas | Fungsi |
|---|---|
| `.app-shell` | Kerangka aplikasi |
| `.sidebar`, `.sidebar__brand`, `.sidebar__nav` | Sidebar: panel permanen ≥ 1024px, drawer di bawahnya |
| `.sidebar-toggle`, `.sidebar-backdrop` | Tombol buka/tutup dan latar drawer |
| `.app-topbar`, `.app-main` | Bilah atas dan area konten |
| `.navbar`, `.navbar--collapsible`, `.navbar__brand`, `.navbar__links`, `.navbar__actions` | Navbar situs; hamburger di bawah 768px |
| Breadcrumb | `.breadcrumb` (lihat bagian 7) |

## 4. Tombol, Badge, Kartu

| Kelas | Fungsi |
|---|---|
| `.btn` | Dasar tombol |
| `.btn--cta` (alias `.btn--primary`) | Oranye, satu aksi utama |
| `.btn--brand` (alias `.btn--secondary`) | Biru |
| `.btn--outline` | Garis |
| `.btn--ghost` | Tombol tanpa latar |
| `.btn--sm`, `.btn--lg` | Ukuran |
| `.badge`, `.badge--primary`, `.badge--secondary` | Badge; secondary memakai teks oranye aksesibel |

Tidak ada `btn--danger`, `badge--success`, `badge--warning`, atau `badge--danger`. Untuk aksi
berbahaya pakai teks yang jelas di dalam dialog; bila perlu warna merah, tambahkan di CSS
aplikasi dengan token (`background: var(--color-danger)`) dan usulkan ke repo design system.
| `.card`, `.card--narrow` (alias `.card--form`, 40rem), `.card--wide` (56rem) | Kartu dan lebarnya |

## 5. Alert, Toast, Dialog

**Alert**: varian `alert--success`, `alert--info`, `alert--warning`, `alert--danger`.
Bagian dalam opsional: `.alert__dot`, `.alert__title`, `.alert__close`.

```html
<div class="alert alert--success alert--dismissible" data-autoclose="8000">
  <p>Konfigurasi tersimpan.</p>
  <button type="button" class="alert__close" data-alert-close aria-label="Tutup">×</button>
</div>
```

`data-autoclose`: angka positif = milidetik; `"false"`, `"0"`, atau tanpa atribut = tidak
otomatis; nilai lain (mis. `"true"`) = 5000 ms. Berhenti saat kursor atau fokus ada di alert.
Alert error (`alert--danger`) tidak boleh auto-close.

**Toast**: dibangun sebagai `.alert.alert--<type>.alert--dismissible` di dalam `.toast-region`
(`role="status"`, `aria-live="polite"`). Teks dimasukkan dengan `textContent`.

```js
DasaUI.toast(pesan, { type: "success" | "info" | "warning" | "danger", title, duration, position });
DasaUI.toast.position = "top-right";   // default "bottom-right"
// duration: default 5000; 0 = tidak tertutup otomatis
// position: top-left, top-center, top-right, bottom-left, bottom-center, bottom-right, center
```

`type: "error"` menghasilkan kelas `alert--error` yang tidak punya gaya; gunakan `danger`.

**Dialog**: `<dialog class="modal">` native. Atribut pembuka dan penutup:

```html
<button type="button" class="btn btn--outline" data-modal-open="dlg-hapus">Hapus</button>

<dialog class="modal" id="dlg-hapus" aria-labelledby="dlg-hapus-judul">
  <div class="modal__header">
    <h2 class="modal__title" id="dlg-hapus-judul">Hapus produk?</h2>
    <button type="button" class="modal__close" data-modal-close aria-label="Tutup">×</button>
  </div>
  <div class="modal__body">
    <p>Produk dan riwayatnya akan dihapus permanen.</p>
  </div>
  <div class="modal__footer">
    <button type="button" class="btn btn--outline" data-modal-close>Batal</button>
    <form method="post" action="{% url 'products:delete' p.pk %}">
      {% csrf_token %}
      <button type="submit" class="btn btn--cta">Ya, hapus</button>
    </form>
  </div>
</dialog>
```

Struktur ini disusun dari aturan CSS (`.modal__header/__title/__close/__body/__footer`) dan
`dasa-ui.js`; belum dirender di browser. Perilaku dari `dasa-ui.js`: `showModal()` untuk
`<dialog>`, fokus ke elemen fokus pertama dan kembali ke pemicu saat ditutup, Tab terjebak
di dalam dialog, klik di luar area dialog menutupnya, Esc ditangani `<dialog>` native.
Pemicu `data-modal-open` memakai satu listener di `document`, jadi juga berlaku untuk
konten hasil swap HTMX. Untuk dialog yang isinya dimuat HTMX, buka dari JS statis:
`DasaUI.openModal("dialog")` setelah event `htmx:after-swap` (tidak diuji di sini).
Detail API: `references/api-js-dan-atribut.md`.

## 6. Tabs, Accordion, Dropdown, Switch, Pilihan

```html
<div class="accordion">
  <details name="faq"><summary>Pertanyaan</summary><div class="accordion__body">Jawaban</div></details>
</div>

<details class="dropdown">            <!-- .dropdown--end untuk rata kanan -->
  <summary class="btn btn--outline btn--sm">Aksi</summary>
  <ul class="dropdown__menu"><li><a href="#">Edit</a></li></ul>
</details>

<label class="switch"><input type="checkbox" role="switch"> Notifikasi</label>
```

- Tabs (ARIA, panah kiri/kanan, Home, End ditangani `dasa-ui.js`):

```html
<div class="tabs" role="tablist" aria-label="Status produk">
  <button type="button" class="tabs__link tabs__link--active" role="tab" id="tab-aktif"
          aria-controls="panel-aktif" aria-selected="true">Aktif</button>
  <button type="button" class="tabs__link" role="tab" id="tab-arsip"
          aria-controls="panel-arsip" aria-selected="false">Arsip</button>
</div>
<div id="panel-aktif" role="tabpanel" aria-labelledby="tab-aktif">...</div>
<div id="panel-arsip" role="tabpanel" aria-labelledby="tab-arsip" hidden>...</div>
```

  Markup ini disusun dari selektor di `dasa-ui.js` dan `components.css`; belum dirender.
- Pilihan: `.choice-chips`, `.choice-segmented`, `.choice-cards`; slider `.slider`.

## 7. Tabel, Pagination, List, Media

- Tabel: `<div class="table-wrap"><table class="table">...</table></div>`. `.table-wrap`
  memberi `overflow-x: auto` dan border; `.table` berlebar 100% dengan `min-width: 36rem`.
- Pagination: `.pagination`, `.pagination__item`, `.pagination__item--active`,
  `.pagination__item--disabled`.
- Breadcrumb: kelas dasar `.breadcrumb`; aturan anaknya menargetkan `li` dan `a`.
- List: `.list`, `.list--divided`, `.list--cards`, `.list--horizontal`, `.list--scrollable`.
- Media: `.media`, `.media--sm|md|lg`, `.aspect-16-9`, `.aspect-4-3`, `.aspect-1-1`,
  `.fit-cover`, `.fit-contain`; pemutar audio `.audio-player`.

## 8. Empty State, Skeleton, Avatar, Tooltip

```html
<div class="empty-state">
  <span class="empty-state__icon" aria-hidden="true">☐</span>
  <h3 class="empty-state__title">Belum ada data</h3>
  <p>Tambahkan data pertama untuk mulai.</p>
</div>

<div aria-busy="true"><span class="skeleton skeleton--text"></span></div>
```

Varian skeleton: `--text`, `--circle`, `--block`. Statistik: `.stat`, `.stat__value`, `.stat__label`.
`.htmx-indicator` tidak punya aturan di Dasa UI; definisikan di CSS aplikasi.

Avatar: `.avatar`, `.avatar--sm`, `.avatar--lg`, `.avatar-group`. Tooltip: `.tooltip` memakai
`::after`; atribut isi teksnya **cek sumber** (renderer A2UI memakai `data-tooltip`).

## 9. Ikon

```html
<svg class="icon icon--sm" aria-hidden="true"><use href="/static/dasa/v2/icons.svg#icon-check"></use></svg>
```

Ukuran `.icon--sm` (16px), `.icon--md` (20px), `.icon--lg` (24px); warna mengikuti
`currentColor`. Tombol yang hanya berisi ikon wajib punya `aria-label`.
