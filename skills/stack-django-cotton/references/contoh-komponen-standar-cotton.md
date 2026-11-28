# Django-Cotton: Contoh Komponen Standar (Dasa UI v2 + Cotton)

## 8. Contoh Komponen Standar (Dasa UI v2 + Cotton)

### Button (`cotton/ui/button.html`)

```html
<c-vars variant="primary" size="" type="button" />

<button
  type="{{ type }}"
  class="btn btn--{{ variant }}{% if size %} btn--{{ size }}{% endif %}"
  {{ attrs }}
>
  {{ slot }}
</button>
```

### Badge (`cotton/ui/badge.html`)

```html
<c-vars variant="primary" dot=False />

<span class="badge badge--{{ variant }}{% if dot %} badge--dot{% endif %}">
  {{ slot }}
</span>
```

### Alert (`cotton/ui/alert.html`)

```html
<c-vars type="info" dismissible=False />

<div
  class="alert alert--{{ type }}{% if dismissible %} alert--dismissible{% endif %}"
  role="alert"
  {{ attrs }}
>
  {{ slot }}
  {% if dismissible %}
    <button class="alert__close" data-alert-close aria-label="Tutup">&times;</button>
  {% endif %}
</div>
```

### Form Field (`cotton/form/field.html`)

```html
<c-vars label="" name="" type="text" help="" required=False />

<div class="field">
  {% if label %}
    <label for="{{ name }}">
      {{ label }}{% if required %} <span aria-label="wajib diisi">*</span>{% endif %}
    </label>
  {% endif %}
  <input
    type="{{ type }}"
    id="{{ name }}"
    name="{{ name }}"
    {% if required %}required{% endif %}
    {{ attrs }}
  >
  {% if help %}
    <small class="field__hint">{{ help }}</small>
  {% endif %}
  <p class="field__error" hidden></p>
</div>
```

### Dashboard Stat Card (`cotton/dashboard/stat_card.html`)

```html
<c-vars title="" value=0 icon="" trend="" is_positive=True />

<article class="card">
  <div class="cluster justify-between items-center">
    <div>
      <p class="text--caption text-muted">{{ title }}</p>
      <p class="text--h2">{{ value }}</p>
      {% if trend %}
        <span class="badge badge--{% if is_positive %}success{% else %}danger{% endif %}">
          {{ trend }}
        </span>
      {% endif %}
    </div>
    {% if icon %}
      <span class="icon icon--lg" aria-hidden="true">{{ icon }}</span>
    {% endif %}
  </div>
</article>
```

### Empty State (`cotton/dashboard/empty_state.html`)

```html
<c-vars title="Belum ada data" description="" icon="📭" action_label="" action_url="" />

<div class="empty-state">
  <span class="empty-state__icon" aria-hidden="true">{{ icon }}</span>
  <h3 class="empty-state__title">{{ title }}</h3>
  {% if description %}
    <p class="text-muted">{{ description }}</p>
  {% endif %}
  {% if action_label and action_url %}
    <c-ui.button variant="primary" hx-get="{{ action_url }}" {{ attrs }}>
      {{ action_label }}
    </c-ui.button>
  {% endif %}
  {{ slot }}
</div>
```

---

## 9. Pattern: HTMX + Cotton

```html
<!-- cotton/ui/item_row.html — Reusable row dengan HTMX built-in -->
<c-vars id="" name="" status="active" />

<tr id="item-{{ id }}">
  <td>{{ name }}</td>
  <td>
    <c-ui.badge variant="{% if status == 'active' %}success{% else %}danger{% endif %}">
      {{ status }}
    </c-ui.badge>
  </td>
  <td>
    <c-ui.button
      variant="ghost"
      hx-get="/items/{{ id }}/edit"
      hx-target="#item-{{ id }}"
      hx-swap="outerHTML"
    >Edit</c-ui.button>
    <c-ui.button
      variant="outline"
      hx-get="/items/{{ id }}/confirm-delete"
      hx-target="#dialog-content"
    >Hapus</c-ui.button>
    {# Konfirmasi lewat <dialog> design system, bukan hx-confirm (dialog native browser) #}
  </td>
</tr>
```

```html
<!-- Live search dengan Cotton -->
<c-form.field
  name="q"
  type="search"
  placeholder="Cari item..."
  hx-get="{% url 'items:search' %}"
  hx-trigger="keyup changed delay:300ms, search"
  hx-target="#item-list"
  hx-indicator="#search-spinner"
/>
<span id="search-spinner" class="htmx-indicator text--caption">Mencari...</span>
```

---

