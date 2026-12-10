# Migrasi dari RDP-UI ke Dasa UI v3

Padanan konsep untuk memindahkan template lama. Nama kelas Dasa UI di kanan berasal dari
`style-guide.html` v3; verifikasi tampilan setelah migrasi. Hal yang tidak ada di v3 ditandai.

| RDP-UI | Dasa UI v3 | Catatan |
|---|---|---|
| PicoCSS + `rdp.css` + `rdp.js` | `v3/styles.css` + `v3/dasa-ui.js` | Dasa UI menyediakan styling dasar sendiri |
| Token `--rdp-*` | `--color-*`, `--font-*`, `--sp-*`, `--radius-*` | Warna brand ikut `data-palette` |
| `rdp-btn rdp-btn--primary` | `btn btn--cta` (oranye) atau `btn--primary` (biru) | |
| `rdp-btn--ghost` / outline | `btn btn--ghost` / `btn btn--outline` | |
| `rdp-badge` | `badge badge--primary/--success/--warning/--danger/--neutral` | |
| `rdp-alert` | tidak ada | Buat di CSS aplikasi dari `--color-*-bg` + `--color-*` |
| `rdp-form-group`, `rdp-label`, `rdp-input` | `.field` > `.field__label` + `.input` | Lihat `forms.md` |
| `rdp-form-feedback` | `.field__error` + `.is-invalid` + `aria-invalid` | |
| `rdp-card` | `card` (`card--tonal`, `card--accent`) | |
| `rdp-modal` | `.modal-backdrop` > `.modal-box` + JS aplikasi | Tanpa focus trap bawaan |
| Kontainer toast buatan sendiri | `DasaUI.toast(pesan, durasiMs)` | Tanpa tipe |
| `rdp-flex`, `rdp-grid-*` | `.stack-sm/-md`, `.row-between`, `.grid-2/3/4` | |
| `rdp-h2`, `rdp-text-muted` | `h2`, `.muted` | |
| Color coding per aplikasi (`--rdp-app-accent`) | `data-palette` per aplikasi | Kontras palet v3 belum diukur; periksa sendiri |

Urutan migrasi yang aman: layout dasar (head + top bar) → form → komponen umum
(tombol, badge, kartu) → halaman satu per satu → hapus `rdp.css`/`rdp.js` setelah tidak ada
kelas `rdp-` tersisa (`grep -r "rdp-" templates/`).
