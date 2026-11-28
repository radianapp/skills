# Migrasi dari RDP-UI ke Dasa UI v2

Padanan konsep untuk memindahkan template lama. Nama kelas Dasa UI di kanan berasal dari
style guide v2; verifikasi tampilan setelah migrasi.

| RDP-UI | Dasa UI v2 | Catatan |
|---|---|---|
| PicoCSS + `rdp.css` + `rdp.js` | `v2/styles.css` + `v2/dasa-ui.js` | Dasa UI menyediakan styling dasar sendiri |
| Token `--rdp-*` | `--color-*`, `--font-*` | Warna brand tetap di semua tema |
| `rdp-btn rdp-btn--primary` | `btn btn--cta` (atau `btn--primary`) | `btn--brand` untuk biru |
| `rdp-btn--ghost` / outline | `btn btn--outline` | |
| `rdp-badge` | `badge` | |
| `rdp-alert` + `onclick` tutup | `alert alert--dismissible` + `alert__close` + `data-alert-close` | Tanpa JS inline |
| `rdp-form-group`, `rdp-label`, `rdp-input` | `.field` berisi label + input | Lihat `forms.md` |
| `rdp-form-feedback` | `.field__error` + `.field--error` + `aria-invalid` | |
| `rdp-card` | `card` | |
| `rdp-modal` | `<dialog>` + `dasa-ui.js` | |
| Kontainer toast buatan sendiri | `DasaUI.toast()` | |
| `rdp-flex`, `rdp-grid-*` | `.cluster`, `.stack`, `.grid`, `.grid--3` | |
| `rdp-h2`, `rdp-caption`, `rdp-text-muted` | `.text--h2`, `.text--caption`, `.text-muted` | |
| Color coding per aplikasi (`--rdp-app-accent`) | `data-palette` per aplikasi | Palet sudah diuji kontras |

Urutan migrasi yang aman: layout dasar (head + app shell) → form → komponen umum
(tombol, alert, kartu) → halaman satu per satu → hapus `rdp.css`/`rdp.js` setelah tidak ada
kelas `rdp-` tersisa (`grep -r "rdp-" templates/`).
