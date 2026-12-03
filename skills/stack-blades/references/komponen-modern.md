# Blades: Komponen Modern

Diuji di Chromium 158 dengan `blades.min.css` 3.1.4 dan CSP `script-src 'self'; style-src 'self'; img-src 'self' data:`.

## 1. Modal tanpa JavaScript (Invoker Commands)

Tombol dengan `command` dan `commandfor` membuka dan menutup `<dialog>` tanpa satu baris JS. Diuji: `show-modal`, Esc, `close` (nilai `value` masuk ke `dialog.returnValue`, hasil uji `confirm`), dan klik di luar dengan `closedby="any"`. Juga jalan pada dialog yang dimasukkan lewat `innerHTML` (konten dinamis, mis. dari HTMX).

```html
<button command="show-modal" commandfor="confirm-delete">Hapus</button>

<dialog id="confirm-delete" closedby="any" aria-labelledby="confirm-delete-title">
  <article>
    <header>
      <button aria-label="Tutup" rel="prev" command="close" commandfor="confirm-delete"></button>
      <h3 id="confirm-delete-title">Hapus data?</h3>
    </header>
    <p>Tindakan ini tidak dapat dibatalkan.</p>
    <footer>
      <button class="secondary" command="request-close" commandfor="confirm-delete">Batal</button>
      <button command="close" commandfor="confirm-delete" value="confirm">Hapus</button>
    </footer>
  </article>
</dialog>
```

- `request-close` memicu event `cancel` lebih dulu seperti Esc, sehingga bisa dicegah dengan `preventDefault()`.
- Tombol harus `<button>` dan tidak mengirim form yang melingkupinya kecuali `type="button"`.
- Animasi fade dan zoom otomatis untuk dialog yang dibuka lewat `showModal()` (CSS saja, hormati reduced motion). `<dialog open>` di markup tidak dianimasikan.
- Lebar dialog: spesifisitas harus lebih tinggi dari `dialog:modal[closedby]`.
- Jika halaman mengunci scroll dengan `.modal-is-open`, bersihkan class di listener `close`, karena browser bisa menutup dialog tanpa tombol kita.

Dukungan browser: Invoker Commands tersedia di Chrome dan Edge 135, Firefox 144, dan Safari 26.2 (caniuse dan MDN, Baseline sejak Desember 2025). Browser lama mengabaikan atribut dan tidak ada yang terbuka. Jika perlu dukungan lebih lama, tambahkan fallback di JS statis:

```javascript
// static/js/modal-fallback.js — hanya jika browser tidak mendukung Invoker Commands
if (!("commandForElement" in HTMLButtonElement.prototype)) {
  document.addEventListener("click", (e) => {
    const btn = e.target.closest("button[command][commandfor]");
    if (!btn) return;
    const dlg = document.getElementById(btn.getAttribute("commandfor"));
    if (!dlg) return;
    const cmd = btn.getAttribute("command");
    if (cmd === "show-modal") dlg.showModal();
    else if (cmd === "close") dlg.close(btn.value || undefined);
    else if (cmd === "request-close") dlg.requestClose ? dlg.requestClose() : dlg.close();
  });
}
```

Fallback di atas tidak diuji (browser uji mendukung Invoker Commands).

Untuk modal yang isinya dimuat HTMX, tombol buka cukup `hx-get` ke `#modal-content` dan pola `stack-htmx` tetap berlaku (listener `htmx:afterSwap` membuka dialog, event `closeModal` dari server menutup). Tombol tutup di dalam konten yang dimuat bisa memakai `command="close"` tanpa JS tambahan.

## 2. Dropdown Popover

```html
<button popovertarget="actions">Aksi</button>
<ul id="actions" popover>
  <li><a href="/edit/">Edit</a></li>
  <li><a href="/duplikat/">Duplikat</a></li>
</ul>
```

Diuji: terbuka dengan `popovertarget`, Esc menutup, dan gaya dropdown Pico dipakai (`--pico-dropdown-*`). Klik di luar menutup, tanpa `z-index` dan tidak terpotong `overflow`. Buka juga bisa lewat `commandfor` (dengan `command="toggle-popover"`) atau `showPopover({ source })` agar menu tahu tombolnya; browser tanpa CSS anchor positioning menampilkannya di tengah layar. `details.dropdown` ala Pico tetap tersedia.

## 3. Float Label

```html
<label>
  <span>Email</span>
  <input type="email" name="email" placeholder=" " required>
</label>
```

- Label dibungkus `<label>` yang berisi `<span>` dan kontrol, atau beri class `has-float-label` pada pembungkus.
- `placeholder=" "` (satu spasi) wajib: browser menandai input kosong dengan `:placeholder-shown`, dan Blades memakainya untuk membesarkan label saat kosong. Diuji: dengan placeholder label tampil besar saat kosong dan mengecil saat fokus; tanpa placeholder label selalu kecil.
- Berlaku untuk `input` (kecuali checkbox, radio, range), `textarea`, dan `select`.
- Pesan error `<small>` tetap tepat setelah input (aturan Pico). Untuk form Django, di `__init__` form: `for f in self.fields.values(): f.widget.attrs.setdefault("placeholder", " ")`.

## 4. Kolom, Tabel, dan Lainnya

- `.columns`: kolom otomatis minimal 25ch per kolom (`columns: 25ch auto`), berguna untuk daftar isi dan daftar panjang. Ada di `blades.min.css`.
- Tabel lebar: pakai `<div class="overflow-auto">` seperti Pico. `table.responsive` dan `.breakout` hanya di build ninja (eksperimental).
- Komponen lain yang ada di `blades.min.css`: timeline, code-block, icon. Belum diuji di skill ini; uji sebelum dipakai.
- Utilitas ninja (`--list-marker`, `sup[style]` sebagai subjudul, teaser tombol, dll.) memakai atribut `style=` dalam contohnya, yang diblokir CSP ketat. Pindahkan ke class di CSS sendiri.
