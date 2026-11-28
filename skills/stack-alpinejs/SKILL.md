---
name: stack-alpinejs
description: >-
  Konvensi Alpine.js untuk interaktivitas sisi klien yang ringan di template
  server-side (Django, Laravel, Rails): state lokal UI (dropdown, tab, toggle,
  validasi ringan) dengan x-data, x-show, x-cloak, komponen dalam fungsi, dan
  kombinasi dengan HTMX. Pakai saat membuat interaksi UI kecil di halaman
  server-rendered atau saat user menyebut Alpine.js. Data dan submit form ke
  server tetap lewat HTMX/form biasa; modal dan toast mengikuti design system
  proyek (mis. stack-dasa-ui).
metadata:
  version: "1.0.0"
  status: active
  domain: stack
  type: knowledge
  phase: build
  roles: "developer, designer"
  tags: "alpinejs, frontend, interactivity, htmx, server-rendered"
  inputs: "template HTML"
  outputs: "komponen Alpine.js sesuai konvensi"
  requires: ""
  next: ""
  dependencies: "Alpine.js 3.x"
  limitations: "Bukan untuk state aplikasi kompleks atau SPA"
  example: "Buat tab sederhana di halaman profil"
  last-reviewed: "2026-11-28"
---

# Alpine.js

## Kapan Dipakai

State lokal UI murni: buka/tutup, tab, accordion, toggle, hitung karakter, validasi ringan
sebelum submit. **Data dari/ke server** (simpan, muat ulang daftar) memakai HTMX atau form
biasa (`stack-htmx`).

## Aturan

1. **Directive, bukan DOM manual:** `x-data`, `x-show`, `x-bind`, `x-model`, `@click`;
   hindari `document.getElementById`/`addEventListener` bila Alpine cukup.
2. **Logika lebih dari satu baris** dipindah ke fungsi komponen:
   ```html
   <div x-data="tabs()">
     <button @click="select('profil')" :aria-selected="active === 'profil'">Profil</button>
     <section x-show="active === 'profil'" x-cloak>...</section>
   </div>
   <script>
     function tabs() {
       return { active: "profil", select(name) { this.active = name; } };
     }
   </script>
   ```
   Untuk banyak komponen, daftarkan dengan `Alpine.data("tabs", ...)` di file JS statis.
3. **`x-cloak`** bersama `x-show` untuk elemen yang awalnya tersembunyi, dengan CSS
   `[x-cloak]{display:none !important}`.
4. **Aksesibilitas:** atribut ARIA (`aria-expanded`, `aria-selected`) di-bind ke state;
   elemen interaktif tetap `<button>`/`<a>` yang bisa difokus keyboard.
5. **Progressive enhancement:** halaman tetap bisa dipakai bila JS gagal untuk alur penting.
6. **Komponen design system menang:** bila design system proyek punya dialog/toast/dropdown
   (mis. Dasa UI `<dialog>` dan `DasaUI.toast`), pakai itu, jangan membuat ulang dengan Alpine.

## Alpine + HTMX

```html
<form hx-post="{% url 'note-create' %}" hx-target="#notes"
      x-data="{ open: true }"
      @htmx:after-request="if ($event.detail.successful) open = false">
```

Gunakan event HTMX (`htmx:after-request`, `htmx:before-request`) untuk mengubah state
Alpine; jangan memanggil API dengan `fetch` di Alpine bila HTMX sudah dipakai.
