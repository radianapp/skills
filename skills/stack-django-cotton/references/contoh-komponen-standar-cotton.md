# Django-Cotton: Contoh Komponen Standar

Nama kelas berasal dari Dasa UI v2 dan sudah dicek terhadap `components.css` (lihat
`stack-dasa-ui`): ada `btn--primary|cta|brand|secondary|outline|ghost`, `badge--primary|secondary`,
`alert--success|info|warning|danger`. **Tidak ada** `btn--danger`, `badge--success`,
`badge--warning`, `badge--danger`, `alert--error`; tambahkan di CSS aplikasi bila perlu.
Struktur Cotton-nya (class:merge, c-vars, attrs) diuji di django-cotton 2.9.0.

## Button (`cotton/ui/button.html`)

```html
<c-vars class:merge="btn" variant="primary" size="" type="button" />
<button type="{{ type }}"
        class="{{ class }} btn--{{ variant }}{% if size %} btn--{{ size }}{% endif %}"
        {{ attrs }}>{{ slot }}</button>
```

## Badge (`cotton/ui/badge.html`)

```html
<c-vars class:merge="badge" variant="primary" />
<span class="{{ class }} badge--{{ variant }}">{{ slot }}</span>
```

## Alert (`cotton/ui/alert.html`)

```html
<c-vars class:merge="alert" type="info" dismissible=False />  {# type: success, info, warning, danger #}
<div class="{{ class }} alert--{{ type }}" role="alert" {{ attrs }}>
  {{ slot }}
  {% if dismissible %}<button type="button" class="alert__close" data-alert-close aria-label="Tutup">&times;</button>{% endif %}
</div>
```

`data-alert-close` dibaca oleh JS design system; tanpa JS itu tombol tidak bereaksi.

## Field Django (`cotton/form/field.html`)

Kirim `BoundField`; Django yang menghasilkan `id`, `aria-invalid`, dan `aria-describedby`.

```html
<c-vars field />
<div class="field">
  {{ field.label_tag }}
  {{ field }}
  {% if field.errors %}<small id="{{ field.auto_id }}_error">{{ field.errors.0 }}</small>{% endif %}
  {% if field.help_text %}<small id="{{ field.auto_id }}_helptext">{{ field.help_text }}</small>{% endif %}
</div>
```

```html
<c-form.field :field="form.name" />
```

Urutan di DOM: error sebelum bantuan. Id `_error` dan `_helptext` sama dengan yang Django
taruh di `aria-describedby` (Django menulis `id_name_helptext id_name_error`; urutan id di
atribut tidak perlu sama dengan urutan visual).

## Input generik (`cotton/form/input.html`)

```html
<c-vars type="text" required=False />
<input type="{{ type }}"{% if required %} required{% endif %} {{ attrs }}>
```

## Stat card (`cotton/dashboard/stat_card.html`)

```html
<c-vars title="" value=0 trend="" is_positive=True />
<article class="card">
  <p class="text--caption">{{ title }}</p>
  <p class="text--h2">{{ value }}</p>
  {% if trend %}<span class="badge badge--{% if is_positive %}primary{% else %}secondary{% endif %}">{{ trend }}</span>{% endif %}
</article>
```

Pakai: `<c-dashboard.stat-card title="Total" :value="total_count" :is_positive="True" />`.

## Empty state (`cotton/dashboard/empty_state.html`)

Meneruskan `attrs` ke komponen lain memakai `:attrs="attrs"`; menulis `{{ attrs }}` di dalam tag `<c-...>` tercetak sebagai teks literal (terbukti).

```html
<c-vars title="Belum ada data" description="" action_label="" action_url="" />
<div class="empty-state">
  <h3>{{ title }}</h3>
  {% if description %}<p>{{ description }}</p>{% endif %}
  {% if action_label and action_url %}
    <c-ui.button hx-get="{{ action_url }}" hx-target="#dialog-content" :attrs="attrs">{{ action_label }}</c-ui.button>
  {% endif %}
  {{ slot }}
</div>
```

## Baris item dengan HTMX (`cotton/ui/item_row.html`)

```html
<c-vars id="" name="" status="active" />
<tr id="item-{{ id }}">
  <td>{{ name }}</td>
  <td><c-ui.badge variant="{% if status == 'active' %}primary{% else %}secondary{% endif %}">{{ status }}</c-ui.badge></td>
  <td>
    <c-ui.button variant="ghost" hx-get="{% url 'items:edit' id %}" hx-target="#item-{{ id }}" hx-swap="outerHTML">Edit</c-ui.button>
    <c-ui.button variant="outline" hx-get="{% url 'items:confirm-delete' id %}" hx-target="#dialog-content">Hapus</c-ui.button>
  </td>
</tr>
```

Konfirmasi hapus lewat `<dialog>` design system, bukan `hx-confirm` (dialog native browser).
Dengan isolasi, `{% url %}` tetap jalan karena tidak butuh konteks parent.

## Live search

```html
<c-form.input type="search" name="q" placeholder="Cari item..."
  hx-get="{% url 'items:search' %}" hx-trigger="keyup changed delay:300ms, search"
  hx-target="#item-list" hx-indicator="#search-spinner" />
<span id="search-spinner" class="htmx-indicator">Mencari...</span>
```

`includeIndicatorStyles:false` di `stack-htmx` berarti `.htmx-indicator` perlu CSS sendiri.
