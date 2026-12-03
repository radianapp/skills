# Komponen Alpine (build CSP)

Semua contoh diuji di Chromium dengan CSP `script-src 'self'`. Pendaftaran ada di
`static/js/alpine-components.js` (lihat `setup.md`).

## Tab

```js
Alpine.data("tabs", () => ({
  active: "profil",
  select(name) { this.active = name; },
  isActive(name) { return this.active === name; },
}));
```

```html
<div x-data="tabs">
  <div role="tablist">
    <button type="button" role="tab" id="tab-profil" aria-controls="panel-profil"
            :aria-selected="isActive('profil')" @click="select('profil')">Profil</button>
    <button type="button" role="tab" id="tab-lain" aria-controls="panel-lain"
            :aria-selected="isActive('lain')" @click="select('lain')">Lain</button>
  </div>
  <section role="tabpanel" id="panel-profil" aria-labelledby="tab-profil"
           x-show="isActive('profil')" x-cloak>...</section>
  <section role="tabpanel" id="panel-lain" aria-labelledby="tab-lain"
           x-show="isActive('lain')" x-cloak>...</section>
</div>
```

Ekspresi `isActive('profil')` memakai pemanggilan method dengan argumen string, yang
didukung build CSP. Navigasi panah keyboard belum diuji; tambahkan bila tab dipakai luas.

## Dropdown

```js
Alpine.data("dropdown", () => ({
  open: false,
  toggle() { this.open = !this.open; },
  close() { this.open = false; },
}));
```

```html
<div x-data="dropdown" @keydown.escape.window="close" @click.outside="close">
  <button type="button" aria-haspopup="true" :aria-expanded="open" @click="toggle">Aksi</button>
  <ul x-show="open" x-cloak>
    <li><a href="{% url 'person-edit' p.pk %}">Edit</a></li>
  </ul>
</div>
```

Terbukti: klik di luar dan Esc menutup, `aria-expanded` mengikuti state. Bila Blades atau
Pico tersedia, pilih `popover`/`<details class="dropdown">` native dulu.

## Counter karakter

```html
<div x-data="{ text: '' }">
  <textarea x-model="text" maxlength="200"></textarea>
  <small x-text="text.length + '/200'"></small>
</div>
```

Objek literal sederhana di `x-data` dan `x-model`/`x-text` jalan di build CSP 3.17.6. Bila
bertambah logika, pindah ke `Alpine.data`. Nilai awal dari server dikirim lewat atribut
`data-*` dan dibaca di `init()` (terbukti); jangan merangkai JS di template:

```js
Alpine.data("counter", () => ({
  n: 0,
  init() { this.n = Number(this.$el.dataset.initial); },
}));
```

```html
<div x-data="counter" data-initial="{{ jumlah }}"><span x-text="n"></span></div>
```

## Fokus elemen

```js
Alpine.data("focuser", () => ({ focusInput() { this.$refs.field.focus(); } }));
```

```html
<div x-data="focuser"><button type="button" @click="focusInput">Cari</button>
<input x-ref="field"></div>
```

## Yang tidak didukung di atribut (build CSP)

| Tidak boleh | Ganti dengan |
|---|---|
| `@click="if (a) b = 1"` | method di komponen |
| `items.map(i => i * 2)` | getter/method di komponen |
| `` `halo ${nama}` `` | `'halo ' + nama` |
