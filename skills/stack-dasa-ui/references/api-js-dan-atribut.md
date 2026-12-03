# Dasa UI v2: API JavaScript dan Atribut

Diverifikasi dari `dasa-ui.js` v2 (sekitar 250 baris, 2026-12-03). Dibaca lewat ringkasan
sumber, belum dijalankan di browser. Bila perilaku penting, cek ulang di berkas yang dipakai.

## Atribut data-*

| Atribut | Dipasang di | Perilaku |
|---|---|---|
| `data-alert-close` | tombol di dalam `.alert` | Klik menutup `.alert` terdekat |
| `data-autoclose` | `.alert` | Angka positif = ms; `"false"`, `"0"`, atau tanpa atribut = mati; nilai lain = 5000 ms |
| `data-modal-open` | pemicu | Nilai = id modal; klik membuka |
| `data-modal-close` | tombol di dalam modal | Klik menutup modal terdekat |
| `data-set-palette` | pemicu | Nilai = nama palet; `""` atau `"dasa"` mengembalikan default |
| `data-palette` | `<html>` | Diset skrip; tidak disimpan (reload mengembalikan) |
| `data-position` | `.toast-region` | Diset skrip |

## API (`window.DasaUI`)

| Fungsi | Fungsi |
|---|---|
| `toast(message, { type, title, duration, position })` | Toast; `type` default `"info"` |
| `toast.position` | Posisi default (awal `"bottom-right"`) |
| `dismissAlert(el)`, `initAlerts(root)` | Tutup atau inisialisasi alert |
| `openModal(idOrEl, triggerEl)`, `closeModal(idOrEl)`, `initModals(root)` | Dialog |
| `initTabs(root)` | Inisialisasi tabs |

`MutationObserver` pada `document.body` menginisialisasi node yang ditambahkan belakangan,
termasuk hasil swap HTMX.

## Event

| Event | Target | Catatan |
|---|---|---|
| `dasa:alert-close` | `.alert` | Bubbles dan dapat dibatalkan (`preventDefault()`) sebelum menutup |
| `dasa:alert-removed` | `document` | Setelah alert dihapus |
| `dasa:palette-changed` | `document` | `detail.palette` |

## Dialog

`openModal` memakai `showModal()` untuk `<dialog>`; untuk elemen lain menambah atribut `open`
dan kelas `is-open`. Fokus pindah ke elemen fokus pertama lalu kembali ke pemicu saat ditutup;
Tab terjebak di dalam modal. Esc ditangani `<dialog>` native; klik di luar `dialog.modal[open]`
menutupnya.

## Tabs

`.tabs[role="tablist"]` berisi `.tabs__link[role="tab"]`; panel dicari lewat `aria-controls`
dan disembunyikan dengan atribut `hidden`; kelas aktif `.tabs__link--active`; mengatur
`aria-selected` dan `tabindex`; tombol panah kiri/kanan, Home, End.

## Dropdown dan navigasi

`details.dropdown[open]` menutup saat klik di luar atau Esc. Esc juga membatalkan centang
`.navbar__toggle-input` dan `.sidebar-toggle-input`.

## Toast

Wadah `.toast-region` dengan `role="status"` dan `aria-live="polite"`; pesan dan judul
dimasukkan dengan `textContent`; wadah kosong dihapus setelah `dasa:alert-removed`.
