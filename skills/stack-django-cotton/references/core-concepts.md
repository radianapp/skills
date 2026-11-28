# Django-Cotton: Core Concepts

## 5. Core Concepts

### 5.1 Slot Default (`{{ slot }}`)

Konten antara tag buka dan tutup komponen.

```html
<!-- cotton/ui/card.html -->
<article class="card">
  {{ slot }}
</article>
```

```html
<!-- Penggunaan di view template -->
<c-ui.card>
  <p>Konten card ini masuk ke {{ slot }}.</p>
</c-ui.card>
```

---

### 5.2 Attributes

String key-value yang diteruskan ke komponen.

```html
<!-- cotton/ui/badge.html -->
<span class="badge badge--{{ variant }}">{{ slot }}</span>
```

```html
<!-- Penggunaan -->
<c-ui.badge variant="success">Aktif</c-ui.badge>
<c-ui.badge variant="danger">Nonaktif</c-ui.badge>
```

---

### 5.3 `<c-vars>` — Default Values & Internal Config

Deklarasikan default value dan variabel internal. `<c-vars>` **tidak masuk** ke `{{ attrs }}`.

```html
<!-- cotton/ui/button.html -->
<c-vars variant="primary" size="md" type="button" />

<button
  type="{{ type }}"
  class="btn btn--{{ variant }} btn--{{ size }}"
  {{ attrs }}
>
  {{ slot }}
</button>
```

```html
<!-- Penggunaan — variant menggunakan default "primary" -->
<c-ui.button>Simpan</c-ui.button>

<!-- Override default -->
<c-ui.button variant="danger" type="submit">Hapus</c-ui.button>

<!-- HTMX otomatis diteruskan via {{ attrs }} -->
<c-ui.button hx-delete="/item/1" hx-confirm="Yakin?">Hapus</c-ui.button>
```

> **Kunci:** `variant`, `size`, `type` di-declare di `<c-vars>` → TIDAK masuk `{{ attrs }}`. `hx-delete`, `hx-confirm` TIDAK di-declare → masuk `{{ attrs }}` otomatis.

---

### 5.4 Named Slots — Konten HTML di Area Tertentu

Gunakan saat konten yang di-pass adalah HTML (bukan string).

```html
<!-- cotton/card/index.html -->
<article class="card">
  {% if header %}
    <header>{{ header }}</header>
  {% endif %}
  <div>{{ slot }}</div>
  {% if footer %}
    <footer>{{ footer }}</footer>
  {% endif %}
</article>
```

```html
<!-- Penggunaan dengan named slots -->
<c-card>
  <c-slot name="header">
    <h3>Judul Card</h3>
    <span class="badge badge--primary">Baru</span>
  </c-slot>

  <p>Konten utama masuk ke slot default.</p>

  <c-slot name="footer">
    <c-ui.button variant="primary" hx-post="/save">Simpan</c-ui.button>
    <c-ui.button variant="ghost">Batal</c-ui.button>
  </c-slot>
</c-card>
```

---

### 5.5 Dynamic Attributes — Pass Python Types & Variables

```html
<!-- Quoteless: untuk literal sederhana dan variabel template -->
<c-ui.badge :count="total_items" />
<c-dashboard.stat-card :is_positive="True" />
<c-form.select :options="category_list" />

<!-- Colon prefix: untuk ekspresi dengan spasi atau quotes -->
<c-form.select :options="['pilihan1', 'pilihan2', 'pilihan3']" />
<c-ui.card :config="{'collapsible': True, 'open': False}" />

<!-- Pass variabel dari context Django view -->
<c-dashboard.stat-card :user="request.user" :stats="user_stats" />
```

---

### 5.6 Boolean Attributes

```html
<!-- Pass nama attribute saja = True otomatis -->
<c-form.input required />         <!-- required=True -->
<c-ui.button disabled />          <!-- disabled=True -->
<c-form.input readonly />         <!-- readonly=True -->

<!-- Penggunaan di komponen -->
<!-- cotton/form/input.html -->
<c-vars type="text" />
<input
  type="{{ type }}"
  {% if required %}required{% endif %}
  {% if disabled %}disabled{% endif %}
  {% if readonly %}readonly{% endif %}
  {{ attrs }}
>
```

---

### 5.7 `{{ attrs }}` — Attribute Proxying

Semua attribute yang TIDAK di-declare di `<c-vars>` otomatis masuk ke `{{ attrs }}`.

```html
<!-- cotton/ui/button.html -->
<c-vars variant="primary" />

<!-- variant di-declare → TIDAK di {{ attrs }} -->
<!-- hx-*, id, class, data-* → masuk {{ attrs }} otomatis -->
<button class="btn btn--{{ variant }}" {{ attrs }}>
  {{ slot }}
</button>
```

```html
<!-- Semua ini diteruskan via {{ attrs }}: -->
<c-ui.button
  id="submit-btn"
  hx-post="/items/create"
  hx-target="#item-list"
  hx-swap="afterbegin"
  hx-disabled-elt="this"
  data-testid="create-button"
>
  Tambah Item
</c-ui.button>
```

---

### 5.8 Compound Components

Untuk komponen kompleks dengan sub-bagian terkait. Gunakan folder dengan `index.html`.

```
cotton/card/
├── index.html    → <c-card>
├── header.html   → <c-card.header>
├── body.html     → <c-card.body>
└── footer.html   → <c-card.footer>
```

```html
<!-- cotton/card/index.html -->
<article class="card {{ class }}">{{ slot }}</article>

<!-- cotton/card/header.html -->
<header>{{ slot }}</header>

<!-- cotton/card/body.html -->
<div>{{ slot }}</div>

<!-- cotton/card/footer.html -->
<footer>{{ slot }}</footer>
```

```html
<!-- Penggunaan — bersih dan semantik -->
<c-card>
  <c-card.header>
    <h3>Statistik Hari Ini</h3>
  </c-card.header>
  <c-card.body>
    <p>Total transaksi: 142</p>
  </c-card.body>
  <c-card.footer>
    <c-ui.button variant="ghost" hx-get="/stats/detail">Lihat Detail</c-ui.button>
  </c-card.footer>
</c-card>
```

---

