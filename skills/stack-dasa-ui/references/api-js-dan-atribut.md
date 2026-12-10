# API JavaScript dan Atribut Dasa UI v3

Diverifikasi dari `v3/dasa-ui.js` (±140 baris, IIFE yang memasang `window.DasaUI`) dan
`css/tokens.css`. Runtime dimuat dengan `<script src=".../dasa-ui.js" defer>`; berjalan sendiri
(`DasaUI.init()`) saat DOM siap.

## Atribut di `<html>`

| Atribut | Nilai | Catatan |
|---|---|---|
| `data-theme` | `light`, `dark` | Tanpa atribut: ikut `prefers-color-scheme` (CSS). `getEffectiveTheme()` di JS juga membaca OS |
| `data-palette` | `dasa`, `mint`, `sky`, `peach`, `lavender`, `sakura`, `aqua` | 7 palet; mengubah `--seed-hue`, `--seed-chroma`, `--accent-hue`. Tidak ada `butter`/`lilac` (v2) |
| `data-density` | `comfortable`, `compact` | `compact` → `--density-factor: 0.78` (menskalakan `--sp-*`) |

Tidak ada `data-device` (profil TV/compact/large v2). Untuk layar sangat besar atau TV, atur
ukuran di CSS aplikasi.

## `DasaUI.*`

| Metode | Fungsi |
|---|---|
| `setTheme('light'\|'dark')` | Set atribut, simpan preferensi, sinkronkan tombol |
| `toggleTheme()` | Balik tema efektif; mengembalikan tema baru |
| `setPalette(nama)` | Set `data-palette` dan simpan (tanpa validasi nama) |
| `setDensity('comfortable'\|'compact')` | Set `data-density` dan simpan |
| `toast(pesan, durasiMs = 2800)` | Toast teks polos (`textContent`, aman dari HTML). Tanpa tipe/judul/tombol tutup. Kontainer `#toastStack` (`aria-live="polite"`) dibuat otomatis |
| `initSplitButtons(scope)` | Pasang buka/tutup `.split-btn__menu` (`is-open`); dipanggil otomatis |
| `initOtpInputs(selector = '.otp-row')` | Perilaku `.otp-input`; dipanggil otomatis |
| `init()` | Muat preferensi, sinkron tombol, init split button dan OTP |

Hal yang **tidak ada** di v3 (ada di v2): `DasaUI.openModal/closeModal`, `data-modal-open/close`,
`data-alert-close`, tabs/dropdown/accordion otomatis, focus trap dialog, dan opsi `type` pada toast.
Lakukan sendiri di JS aplikasi bila dibutuhkan, jangan memanggil metode yang tidak ada.

## Penyimpanan preferensi

`localStorage` kunci `dasa_ui_v3_prefs` berisi `{theme, palette, density}`, dimuat saat `init()`
(bisa menimpa atribut `<html>` dari server setelah halaman tampil, sehingga ada kedipan bila
berbeda). `try/catch` melindungi dari penyimpanan yang diblokir. Untuk mencegah kedipan,
set atribut dari preferensi pengguna di server dan samakan kunci bila perlu.

## Id yang dikenali runtime

`#themeToggle` (atau `#index-theme-toggle`): ikon bulan/matahari, `aria-pressed`, `title`.
`#densityToggle`: `aria-pressed` dan `title`. Runtime **tidak** memasang handler klik pada
keduanya; panggil `DasaUI.toggleTheme()` / `DasaUI.setDensity()` dari JS aplikasi.

## Catatan implementasi

- `toast` menyisipkan `message` sebagai teks; jangan berharap markup HTML di dalamnya.
- Handler penutup menu split button dipasang di `document` setiap `initSplitButtons` dipanggil;
  hindari memanggil berulang untuk scope yang sama.
- Respons HTMX yang menyisipkan `.split-btn` atau `.otp-row` baru perlu memanggil
  `DasaUI.initSplitButtons(el)` / `DasaUI.initOtpInputs()` pada `htmx:afterSwap`.
- `prefers-reduced-motion: reduce` sudah dipatuhi di CSS (animasi dan transisi hampir nol).
