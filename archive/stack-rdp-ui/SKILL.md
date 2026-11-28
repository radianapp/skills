---
name: stack-rdp-ui
description: >-
  [DEPRECATED: pakai stack-dasa-ui] Panduan design system RDP-UI di atas PicoCSS: setup, design token (CSS variables --rdp-*), tipografi, layout, komponen, color coding aplikasi, dark mode, aksesibilitas, dan pola app shell dashboard. Pakai saat proyek memakai RDP-UI dan perlu membuat atau meninjau UI. Untuk proyek dengan design system lain (mis. Dasa UI), pakai skill design system tersebut.
metadata:
  version: "2.0.0"
  status: archived
  replaced-by: "stack-dasa-ui"
  domain: stack
  type: knowledge
  phase: build
  roles: "developer, designer"
  tags: "rdp-ui, design-system, css-variables, components, dark-mode, accessibility"
  inputs: "template HTML proyek yang memakai RDP-UI"
  outputs: "UI sesuai token dan komponen RDP-UI"
  dependencies: "RDP-UI v1 di atas PicoCSS"
  limitations: "Hanya untuk proyek yang memakai RDP-UI"
  example: "Buat app shell dashboard dengan sidebar memakai RDP-UI"
  last-reviewed: "2026-11-28"
---
# RDP-UI Design System

---

> **Cara memakai**: prinsip dan checklist di file ini selalu berlaku. Detail per topik ada di `references/` (lihat tabel Panduan Detail); baca hanya bagian yang sedang dikerjakan. Konvensi proyek (`AGENTS.md`, `CLAUDE.md`, ADR) menang jika berbeda dengan skill ini.

## 1. Prinsip Utama (Selalu Aktif)

1. **RDP-UI di atas PicoCSS** — RDP-UI adalah extension, bukan pengganti. Load urutan: PicoCSS → rdp.css → rdp.js.
2. **CSS Variables only** — Jangan pernah hardcode warna, spacing, atau radius. Selalu gunakan `var(--rdp-*)`.
3. **Semantic HTML first** — Gunakan elemen HTML yang tepat sebelum menambah class.
4. **Component-first** — Jika komponen RDP sudah ada, jangan buat ulang dari scratch.
5. **Server-driven UI** — Render dari Django template, bukan client-side JavaScript.
6. **Mobile-first** — Mulai dari tampilan mobile, scale up ke desktop.
7. **Accessible by default** — WCAG 2.2 bukan opsional.

---

## Panduan Detail

Isi lengkap dipecah per topik agar hanya bagian yang relevan dibaca. Buka file sesuai kebutuhan:

| File | Bagian | Baca saat |
|---|---|---|
| `references/setup-wajib.md` | 2. Setup Wajib; 3. Design Tokens — CSS Variables; 4. Typography | mengerjakan topik tersebut |
| `references/layout-system.md` | 5. Layout System | mengerjakan topik tersebut |
| `references/komponen.md` | 6. Komponen | mengerjakan topik tersebut |
| `references/app-color-coding.md` | 7. App Color Coding; 8. Dark Mode; 9. Accessibility Rules; 10. Pattern Lengkap — Dashboard App Shell | mengerjakan topik tersebut |

## 11. Do & Don't

### ✅ DO

```html
<!-- Gunakan CSS variable -->
<div style="color: var(--rdp-text-secondary);">Teks sekunder</div>

<!-- Gunakan komponen RDP yang sudah ada -->
<button class="rdp-btn rdp-btn--primary">Simpan</button>

<!-- Semantic HTML + class RDP -->
<article class="rdp-card">
  <h3>Judul</h3>
</article>

<!-- Label selalu ada untuk form -->
<label class="rdp-label" for="input-id">Nama</label>
<input id="input-id" type="text">
```

### ❌ DON'T

```html
<!-- ❌ Jangan hardcode warna -->
<div style="color: #868E96;">Teks</div>

<!-- ❌ Jangan buat komponen dari scratch jika RDP sudah punya -->
<button style="background: navy; color: white; border-radius: 8px;">Simpan</button>

<!-- ❌ Jangan pakai jQuery atau Alpine untuk hal yang bisa HTMX -->
<button onclick="fetch('/action').then(...)">Aksi</button>

<!-- ❌ Jangan override PicoCSS variable tanpa lewat RDP token -->
<style>:root { --pico-primary: red; }</style>

<!-- ❌ Jangan lupa aria-label untuk tombol ikon -->
<button class="rdp-btn">🗑️</button>

<!-- ❌ Jangan duplikasi komponen yang sudah ada di RDP-UI -->
```

---

## 12. Checklist Sebelum Submit UI

- [ ] PicoCSS di-load **sebelum** rdp.css
- [ ] Tidak ada warna hardcoded — semua `var(--rdp-*)`
- [ ] Semua tombol menggunakan class `rdp-btn` + modifier
- [ ] Semua form field memiliki `<label>` yang terasosiasi via `for`/`id`
- [ ] Loading state ada pada setiap action async (HTMX/AI)
- [ ] `aria-label` tersedia pada tombol ikon
- [ ] `aria-live` pada container yang diupdate HTMX
- [ ] Modal menggunakan `<dialog>` native + class `rdp-modal`
- [ ] App color coding diterapkan via `--rdp-app-accent`
- [ ] Responsive: test di 375px (mobile) dan 1280px (desktop)
- [ ] Dark mode tidak pecah (`data-theme="dark"`)
- [ ] Tidak ada `!important` custom kecuali benar-benar darurat

---

*Skill ini mengacu pada RDP-UI v1.0.0. CSS source: https://cdn.radian.web.id/assets/rdp.css. Lihat skill `stack-htmx` dan skill `stack-django` untuk integrasi backend dan interaktivitas.*
