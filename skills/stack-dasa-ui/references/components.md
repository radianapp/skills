# Dasa UI v2: Komponen

Kelas di bawah berasal dari style guide v2. Bagian yang tidak terdokumentasi ditandai
**cek sumber**: buka `ui.dasa.my.id/v2/style-guide.html` atau `dasa-ui.js` sebelum dipakai.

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
| Heading, tombol | `--font-display` (Montserrat) |
| Navigasi, label UI | `--font-body` (DM Sans) |
| Paragraf panjang | `--font-copy` (Roboto) |

Kelas teks: `.text--h1` … `.text--h5`, `.text--body`, `.text--caption` (12px). Heading
cair: H1 26–36px, H2 20–26px, H3 17–20px; body 16px; label UI 14px.

Warna brand (tetap di semua tema): navy `#00092C` (teks), `#142B4F` (heading, nav aktif),
biru `#086AD8` (hover `#378CFF`), oranye `#FF5F00` (hover `#D94F00`), teks oranye kecil
`#C24100`. Token adaptif: `--color-bg`, `--color-surface`, `--color-surface-muted`,
`--color-border`.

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
| Breadcrumb | Tersedia (**cek sumber** untuk markup) |

## 4. Tombol, Badge, Kartu

| Kelas | Fungsi |
|---|---|
| `.btn` | Dasar tombol |
| `.btn--cta` (alias `.btn--primary`) | Oranye, satu aksi utama |
| `.btn--brand` (alias `.btn--secondary`) | Biru |
| `.btn--outline` | Garis |
| `.btn--sm`, `.btn--lg` | Ukuran |
| `.badge`, `.badge--secondary` | Badge; secondary memakai teks oranye aksesibel |
| `.card`, `.card--narrow` (alias `.card--form`, 40rem), `.card--wide` (56rem) | Kartu dan lebarnya |

## 5. Alert, Toast, Dialog

**Alert** (Informasi, Berhasil, Peringatan, Gagal; nama kelas varian **cek sumber**):

```html
<div class="alert alert--dismissible" data-autoclose="8000">
  <p>Konfigurasi tersimpan.</p>
  <button class="alert__close" data-alert-close aria-label="Tutup">×</button>
</div>
```

`data-autoclose` berhenti saat kursor di atasnya. Alert error tidak boleh auto-close.

**Toast**:

```js
DasaUI.toast(pesan, { type: "success" | "info" | "warning" | "error", title, duration, position });
DasaUI.toast.position = "top-right";   // default "bottom-right"
// position: top-left, top-center, top-right, bottom-left, bottom-center, bottom-right, center
```

**Dialog**: `<dialog>` native dengan focus trap dan pengembalian fokus dari `dasa-ui.js`.
Atribut pembuka/penutup **cek sumber** pada versi yang dipakai. Untuk konfirmasi hapus:
isi dialog dengan penjelasan dampak, tombol batal (sekunder) dan tombol aksi (jelas
berbahaya), form POST di dalam dialog.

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

- Tabs: `.tabs-group` (ARIA tabs; markup lengkap **cek sumber**).
- Pilihan: `.choice-chips`, `.choice-segmented`, `.choice-cards`; slider `.slider`.

## 7. Tabel, Pagination, List, Media

- Tabel responsif bisa digulir horizontal sampai lebar 320px; pagination tersedia
  (kelas **cek sumber**).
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

Avatar: `.avatar`, `.avatar--sm`, `.avatar--lg`, `.avatar-group`. Tooltip tersedia
(**cek sumber**).

## 9. Ikon

```html
<svg class="icon icon--sm" aria-hidden="true"><use href="/static/dasa/v2/icons.svg#icon-check"></use></svg>
```

Ukuran `.icon--sm` (16px), `.icon--md` (20px), `.icon--lg` (24px); warna mengikuti
`currentColor`. Tombol yang hanya berisi ikon wajib punya `aria-label`.
