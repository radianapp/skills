---
name: stack-django-cotton
description: >-
  Panduan komponen template Django-Cotton: struktur direktori, penamaan, c-vars, proxy attrs untuk atribut HTMX, slot, pola layout, render_component sebagai partial HTMX, komponen standar di atas design system, serta do dan don't. Pakai saat membuat, merapikan, atau meninjau komponen UI di template Django, layout halaman, atau partial HTMX berbasis Cotton.
metadata:
  version: "2.1.0"
  status: active
  domain: stack
  type: knowledge
  phase: build
  roles: "developer, designer"
  tags: "django-cotton, components, templates, htmx, design-system"
  inputs: "template Django dan design system proyek"
  outputs: "komponen Cotton dan layout"
  dependencies: "django-cotton 2 + design system proyek"
  limitations: "Hanya template server-side Django"
  example: "Buat komponen Cotton tombol dan modal yang meneruskan atribut hx-*"
  last-reviewed: "2026-11-28"
---
# Django-Cotton

---

> **Cara memakai**: prinsip dan checklist di file ini selalu berlaku. Detail per topik ada di `references/` (lihat tabel Panduan Detail); baca hanya bagian yang sedang dikerjakan. Konvensi proyek (`AGENTS.md`, `CLAUDE.md`, ADR) menang jika berbeda dengan skill ini.

## 1. Prinsip Utama (Selalu Aktif)

1. **Component first** — Setiap UI yang dipakai lebih dari sekali WAJIB jadi komponen Cotton.
2. **Single responsibility** — Satu komponen = satu tanggung jawab. Jangan buat komponen monolitik.
3. **Composition over inheritance** — Susun UI dari komponen kecil, bukan satu template besar.
4. **`{{ attrs }}` untuk HTMX** — Semua komponen interaktif WAJIB proxy `{{ attrs }}` agar `hx-*` attributes otomatis diteruskan.
5. **`<c-vars>` untuk defaults** — Semua default value dan internal config dideklarasikan di `<c-vars>`, bukan hardcoded di HTML.
6. **Token design system** — Semua class dan variabel CSS berasal dari design system proyek (mis. kelas Dasa UI v2 seperti `btn`, `field`, `card`), bukan hardcoded style.
7. **No Python required** — Komponen Cotton = file HTML saja. Jangan buat templatetag Python jika Cotton bisa melakukannya.

---

## Panduan Detail

Isi lengkap dipecah per topik agar hanya bagian yang relevan dibaca. Buka file sesuai kebutuhan:

| File | Bagian | Baca saat |
|---|---|---|
| `references/setup.md` | 2. Setup; 3. Struktur Direktori; 4. Naming Convention | mengerjakan topik tersebut |
| `references/core-concepts.md` | 5. Core Concepts | mengerjakan topik tersebut |
| `references/layout-pattern.md` | 6. Layout Pattern; 7. `render_component()` — Cotton sebagai HTMX Partial | mengerjakan topik tersebut |
| `references/contoh-komponen-standar-cotton.md` | 8. Contoh Komponen Standar (Dasa UI v2 + Cotton); 9. Pattern: HTMX + Cotton | mengerjakan topik tersebut |

## 10. Do & Don't

### DO

```html
<!-- Gunakan c-vars untuk semua default -->
<c-vars variant="primary" size="md" />

<!-- Proxy attrs di semua komponen interaktif -->
<button class="btn btn--{{ variant }}" {{ attrs }}>{{ slot }}</button>

<!-- Named slot untuk konten HTML kompleks -->
<c-card>
  <c-slot name="header"><h3>Judul</h3></c-slot>
  Konten
</c-card>

<!-- Compound component untuk komponen dengan sub-bagian -->
<c-card>
  <c-card.header>Header</c-card.header>
  <c-card.body>Body</c-card.body>
</c-card>

<!-- render_component() untuk HTMX partial dari view -->
return HttpResponse(render_component(request, "ui.item-row", id=item.pk, ...))

<!-- Dynamic attribute dengan : untuk variable/types -->
<c-stat-card :value="total_count" :is_positive="True" />
```

### DON'T

```html
<!-- Jangan hardcode style, gunakan token design system -->
<button style="background: navy; border-radius: 8px;">Simpan</button>

<!-- Jangan lupa attrs — HTMX tidak akan jalan -->
<button class="btn btn--{{ variant }}">{{ slot }}</button>

<!-- Jangan buat komponen monolitik -->
<!-- cotton/entire-dashboard.html — terlalu besar -->

<!-- Jangan duplikasi HTML — buat komponen -->
<!-- Jika ada 2+ tempat dengan HTML yang sama, jadikan komponen -->

<!-- Jangan pakai include untuk sesuatu yang butuh params banyak -->
{% include "partials/card.html" with title="Judul" variant="primary" user=request.user %}
<!-- Lebih baik: -->
<c-card title="Judul" variant="primary" :user="request.user" />

<!-- Jangan pass HTML sebagai attribute string, gunakan named slot -->
```

---

## 11. Checklist Sebelum Submit Komponen

- [ ] File berada di `templates/cotton/` dengan nama `snake_case.html`
- [ ] Semua default value di-declare di `<c-vars>`
- [ ] Komponen interaktif memiliki `{{ attrs }}` pada elemen utama
- [ ] Menggunakan kelas dan token design system proyek (mis. Dasa UI v2), tanpa inline style atau warna hardcoded
- [ ] Named slot digunakan untuk konten HTML (bukan attribute string)
- [ ] Boolean attributes di-handle dengan `{% if var %}attr{% endif %}`
- [ ] Komponen yang dikembalikan HTMX menggunakan `render_component()`
- [ ] Error form response menggunakan status `422`
- [ ] Ada `aria-label` pada elemen interaktif tanpa teks
- [ ] Compound component digunakan untuk komponen dengan 3+ sub-bagian

---

## 12. Referensi Cepat

| Kebutuhan | Sintaks |
|-----------|---------|
| Include komponen | `<c-nama-komponen />` |
| Komponen di subfolder | `<c-folder.nama-komponen />` |
| Compound component | `<c-card.header>` |
| Default value | `<c-vars key="default" />` |
| Pass variable | `<c-comp :var="django_var" />` |
| Pass Python type | `<c-comp :opts="['a','b']" />` |
| Boolean true | `<c-comp required />` |
| Named slot | `<c-slot name="header">HTML</c-slot>` |
| Proxy semua attrs | `{{ attrs }}` di template komponen |
| Kembalikan dari view | `render_component(request, "nama", key=val)` |

---

*Skill ini dirancang untuk stack: Django 5 + Django-Cotton 2.x + Dasa UI v2 + HTMX 2.x. Lihat skill `stack-dasa-ui` untuk komponen dan token desain dan skill `stack-htmx` untuk pola interaktivitas.*
