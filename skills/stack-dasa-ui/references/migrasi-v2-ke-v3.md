# Migrasi Dasa UI v2 ke v3

v3 bukan pembaruan kecil: token, atribut, dan banyak komponen berubah. Folder `v2/` dan `v3/`
bisa berdampingan di satu proyek, jadi migrasi bisa per halaman. Mulai dengan menimbang apakah
perlu: proyek yang bergantung pada app shell, tabs, alert, `<dialog class="modal">`, atau profil
TV v2 akan kehilangan komponen itu di v3.

## Berkas dan setup

| v2 | v3 |
|---|---|
| `styles.css` (3 `@import`: `tokens.css`, `components.css`, `palettes.css`) | `styles.css` satu berkas lengkap. `css/components.css` v3 hanya mengimpor `tokens.css` dan `a2ui.css` (tanpa komponen dasar), jadi pakai `styles.css` |
| `dasa-ui.js` (tabs, dropdown, dialog, alert, toast bertipe) | `dasa-ui.js` kecil: tema, palet, density, toast polos, split button, OTP |
| `icons.svg` | tidak ada |
| `a2ui/*` runtime | tidak ada (hanya `a2ui-v2-schema.json` + CSS) |
| Font DM Sans / Roboto | Plus Jakarta Sans, Inter, JetBrains Mono; **dimuat halaman sendiri** (Google Fonts di demo), tidak diimpor `styles.css`. Self-host bila CDN dilarang |

Updater resmi: `https://ui.dasa.my.id/scripts/update-dasa-ui.ps1` / `.sh` (`-Target`, `--dry-run`,
`-Version v2` untuk tetap di v2). Baca skrip sebelum menjalankan; hanya menyalin 6 berkas v3.

## Atribut `<html>`

| v2 | v3 |
|---|---|
| `data-theme="light\|dark"` | sama |
| `data-palette`: mint, sky, peach, lavender, sakura, butter, aqua, lilac | `dasa`, `mint`, `sky`, `peach`, `lavender`, `sakura`, `aqua` (tanpa `butter`/`lilac`; warna brand ikut palet) |
| `data-device="compact\|regular\|large\|tv"` | tidak ada; ganti `data-density="comfortable\|compact"` |

## Padanan kelas

| v2 | v3 | Catatan |
|---|---|---|
| `btn--brand` | `btn--primary` | `btn--cta` tetap oranye |
| `btn--danger` (tidak ada) | `btn--danger` (ada) | |
| `badge--primary/--secondary` | `badge--primary/--success/--warning/--danger/--neutral` | `badge--success/--danger` kini ada |
| `.field` + `input` polos, `.field--error`, `.field__checkbox`, `.field--sm` | `.field` + `.field__label` + `.input/.textarea/.select`, `.is-invalid`; lainnya tidak ada | Lihat `forms.md` |
| `.form`, `.card--form`, `.form-row`, `.fieldset` | tidak ada | Buat pembungkus di CSS aplikasi |
| `<dialog class="modal">` + `data-modal-open/close` | `.modal-backdrop.is-open` > `.modal-box`, JS sendiri | Atau `<dialog>` native |
| `.alert`, `alert--success/info/warning/danger` | tidak ada | Buat dari token `--color-*-bg` |
| `DasaUI.toast(msg, {type, title, duration})` | `DasaUI.toast(msg, durasiMs)` | Tanpa tipe; ubah semua pemanggil |
| `.tabs[role=tablist]`, `.tabs__link` | `.sub-tabs` > `.sub-tab.is-active` | Perilaku dan ARIA dibuat sendiri |
| `.table-wrap` + `.table` | `.table-wrap` + `.dasa-table` | |
| `.app-shell`, sidebar, `.stack/.cluster/.grid--3` | `.container`, `.stack-sm/-md`, `.grid-2/3/4`, `.bento-grid` | Tidak ada sidebar |
| `.text--h2`, `.text-muted` | `h2`, `.muted` | |
| `--color-brand-secondary-text` | `--color-secondary-text` | |
| `--font-copy` (Roboto) | `--font-body` (Inter) | |

## Urutan migrasi yang aman

1. Tambah `v3/` berdampingan dan muat v3 hanya di halaman yang dimigrasi (jangan muat v2 dan v3
   di halaman yang sama: nama kelas `.btn`, `.card`, `.field`, `.badge` bentrok).
2. Migrasi layout dasar (head, atribut `<html>`, top bar) lalu form, lalu komponen lain.
3. Ganti semua `DasaUI.toast(..., {type})`, `data-modal-open`, dan `DasaUI.openModal` karena
   tidak ada di v3 (`grep -rE "data-modal-|openModal|type:" templates/ static/`).
4. Uji tema gelap, tiap palet yang dipakai, density compact, dan layar ≤ 375px.
5. Hapus `v2/` dari proyek setelah tidak ada halaman yang memuatnya.
