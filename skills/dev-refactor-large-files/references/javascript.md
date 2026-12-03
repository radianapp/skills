# JavaScript: Pecah Berkas Statis dan Modul

Dua keadaan yang berbeda caranya: berkas statis yang dimuat lewat `<script>` (proyek tanpa bundler,
mis. Django + HTMX + Alpine build CSP) dan ES module (`import`/`export`). `refactor_check.py`
tidak berlaku untuk JavaScript; ikuti langkah manual di bawah.

## 1. Berkas statis tanpa bundler (Alpine build CSP)

Komponen `Alpine.data` di satu `static/js/alpine-components.js` boleh dipecah menjadi
`static/js/components/<nama>.js`, satu komponen atau satu kelompok fitur per berkas:

```javascript
// static/js/components/toggle.js
document.addEventListener("alpine:init", () => {
  Alpine.data("toggle", () => ({ open: false, flip() { this.open = !this.open; } }));
});
```

```html
<!-- base.html: semua berkas komponen SEBELUM Alpine; semuanya defer agar urutan terjaga -->
<script defer src="{% static 'js/components/counter.js' %}"></script>
<script defer src="{% static 'js/components/toggle.js' %}"></script>
<script defer src="{% static 'vendor/alpine-csp.min.js' %}"></script>
```

**Teramati** (Chromium, Alpine CSP 3.x, `script-src 'self'`): bila satu berkas komponen lupa
dimuat, atau dimuat setelah Alpine, komponen lain tetap bekerja dan hanya komponen itu yang mati
dengan `Alpine Expression Error: Undefined variable: toggle` di konsol. Kegagalannya parsial dan
diam, jadi:

1. Daftar semua `Alpine.data("<nama>"` sebelum memecah; tiap nama harus ada di tepat satu berkas
   baru.
2. Semua berkas komponen dimuat di template dasar, sebelum Alpine, dengan `defer`.
3. Uji di browser: buka halaman yang memakai tiap komponen dan pastikan konsol bersih. Tanpa
   browser, setidaknya `grep` setiap nama `x-data="..."` di template terhadap daftar `Alpine.data`.
4. Lebih banyak berkas berarti lebih banyak request; untuk proyek kecil, satu berkas per kelompok
   fitur biasanya cukup.

Fungsi global biasa (`window.namaFungsi`) yang dipakai di template atau berkas lain: cari semua
pemakai sebelum memindah, dan pertahankan urutan pemuatan (berkas pendefinisi sebelum pemakai).

## 2. ES module

```
src/billing.js        →   src/billing/
                           ├── index.js        # re-export saja
                           ├── invoices.js
                           └── payments.js
```

```javascript
// src/billing/index.js
export { createInvoice } from "./invoices.js";
export { recordPayment } from "./payments.js";
```

- `import ... from "./billing.js"` tidak otomatis menemukan `./billing/index.js` di browser atau
  Node ESM (resolusi folder hanya di beberapa bundler). Perbarui path impor pemanggil menjadi
  `./billing/index.js`, atau pertahankan `billing.js` berisi `export * from "./billing/index.js"`.
- `export *` tidak membawa `default`; ekspor default perlu ditulis ulang eksplisit.
- Mock di test (`vi.mock`, `jest.mock`) menunjuk path modul; arahkan ke modul baru seperti pada
  Python.
- Efek samping tingkat modul (registrasi, listener) berjalan saat diimpor; pastikan modulnya tetap
  diimpor di titik masuk.

Verifikasi: test unit, build/bundler bila ada, dan pemeriksaan di browser untuk halaman yang memakai
modul itu.
