# PicoCSS: Komponen Native dan Variabel

Diuji di Chromium dengan Pico 2.1.1, termasuk CSP `script-src 'self'; style-src 'self'` dan `img-src 'self' data:`.

## 1. Tombol

```html
<button>Simpan</button>
<button class="secondary">Batal</button>
<button class="contrast">Penting</button>
<button class="outline">Outline</button>
<button class="outline secondary">Outline sekunder</button>
<a href="/x" role="button">Link berbentuk tombol</a>
```

Pico tidak punya class `.btn`. Class `btn` dan `btn--*` hanya ada jika lapisan brand proyek mendefinisikannya.

## 2. Card, Accordion, Progress, Tooltip

```html
<article>
  <header>Judul</header>
  <p>Konten.</p>
  <footer><button>Aksi</button></footer>
</article>

<details><summary>Pertanyaan</summary><p>Jawaban.</p></details>

<progress value="75" max="100">75%</progress>     <!-- determinate -->
<progress></progress>                              <!-- indeterminate -->

<button data-tooltip="Klik untuk menyimpan">Simpan</button>
<button data-tooltip="Tidak dapat diedit" data-placement="bottom" disabled>Edit</button>
```

Ikon accordion dan select memakai `data:` SVG: CSP wajib `img-src 'self' data:` (lihat `setup.md`).

## 3. Modal `<dialog>` (tanpa inline handler)

Diuji: `<dialog>` tertutup tidak tampil, `showModal()` menampilkannya, tombol Esc menutup, dan penutup via atribut `data-*` bekerja di bawah CSP.

```html
<button data-modal-open="my-modal">Buka</button>

<dialog id="my-modal" aria-labelledby="my-modal-title">
  <article>
    <header>
      <button type="button" aria-label="Tutup" rel="prev" data-modal-close></button>
      <h3 id="my-modal-title">Judul</h3>
    </header>
    <p>Konten.</p>
    <footer>
      <button type="button" class="secondary" data-modal-close>Batal</button>
      <button type="submit">Konfirmasi</button>
    </footer>
  </article>
</dialog>
```

```javascript
// static/js/modal.js
document.addEventListener("click", (e) => {
  const open = e.target.closest("[data-modal-open]");
  if (open) document.getElementById(open.dataset.modalOpen).showModal();
  const close = e.target.closest("[data-modal-close]");
  if (close) close.closest("dialog").close();
});
```

Untuk modal yang isinya dimuat HTMX, ikuti pola `stack-htmx` (`#modal-content` dan event `closeModal`).

## 4. Dropdown

```html
<details class="dropdown">
  <summary>Akun</summary>
  <ul dir="rtl">
    <li><a href="/profil/">Profil</a></li>
    <li><a href="/keluar/">Keluar</a></li>
  </ul>
</details>
```

`dir="rtl"` pada `<ul>` merapatkan menu ke kanan (didukung CSS Pico), berguna untuk dropdown di sisi kanan `nav`.

## 5. Tabel

`<figure>` **tidak** men-scroll (diuji: `overflow-x: visible`). Pakai `.overflow-auto`:

```html
<div class="overflow-auto">
  <table class="striped">
    <thead><tr><th scope="col">Nama</th><th scope="col">Status</th></tr></thead>
    <tbody>
      {% for item in items %}
        <tr><td>{{ item.name }}</td><td>{{ item.status }}</td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>
```

## 6. Loading State

`aria-busy="true"` pada elemen apa pun menampilkan spinner Pico. HTMX tidak mengisi atribut itu sendiri; tulis di HTML statis akan berputar selamanya. Pasang lewat event (diuji: aktif selama request, hilang setelahnya):

```javascript
// static/js/htmx-init.js
document.addEventListener("htmx:beforeRequest", (e) => e.detail.elt.setAttribute("aria-busy", "true"));
document.addEventListener("htmx:afterRequest", (e) => e.detail.elt.removeAttribute("aria-busy"));
```

Kombinasikan dengan `hx-disabled-elt="this"` agar tombol tidak diklik ganda. Alternatif untuk elemen terpisah: `<span class="htmx-indicator" aria-busy="true">` dengan CSS `.htmx-indicator` dari `stack-htmx`.

## 7. Variabel yang Sering Diubah

Non-warna (cukup `:root`, setelah Pico):

```css
:root {
  --pico-font-family: var(--brand-sans);
  --pico-border-radius: var(--brand-radius-md);
  --pico-spacing: 1rem;
  --pico-typography-spacing-vertical: 1rem;
  --pico-form-element-spacing-vertical: 0.75rem;
  --pico-form-element-spacing-horizontal: 1rem;
  --pico-transition: 0.2s ease-in-out;
  --pico-nav-element-spacing-vertical: 1rem;
  --pico-nav-element-spacing-horizontal: 0.5rem;
}
```

Warna (`--pico-primary`, `--pico-primary-background`, `--pico-primary-hover-background`, dst) wajib memakai tiga blok selector tema di `setup.md` bagian 5. Jangan menimpa selector Pico (`button { ... !important }`).
