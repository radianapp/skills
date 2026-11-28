---
name: stack-htmx
description: >-
  Panduan HTMX 2 dengan Django: atribut inti, swap, trigger, pola CRUD, live search, infinite scroll, modal, validasi real-time, response header dari server, loading state, CSRF, event, toast, dan out-of-band swap. Pakai saat menambahkan interaktivitas tanpa SPA, partial update, atau meninjau kode dengan atribut hx-*. Bukan untuk aplikasi SPA berbasis JSON.
metadata:
  version: "2.0.0"
  status: active
  domain: stack
  type: knowledge
  phase: build
  roles: "developer"
  tags: "htmx, hypermedia, partial-update, django, interactivity"
  inputs: "view dan template Django"
  outputs: "view yang mengembalikan fragment HTML dan template hx-*"
  dependencies: "HTMX 2 + django-htmx"
  limitations: "Bukan untuk SPA berbasis JSON"
  example: "Buat live search daftar karyawan dengan HTMX"
  last-reviewed: "2026-11-28"
---
# HTMX

---

> **Cara memakai**: prinsip dan checklist di file ini selalu berlaku. Detail per topik ada di `references/` (lihat tabel Panduan Detail); baca hanya bagian yang sedang dikerjakan. Konvensi proyek (`AGENTS.md`, `CLAUDE.md`, ADR) menang jika berbeda dengan skill ini.

## 1. Prinsip Utama

1. **Server renders HTML, bukan JSON** — HTMX menukar fragment HTML, bukan data JSON.
2. **Hypermedia as the engine** — URL dan HTTP method adalah kontrak utama, bukan event JS.
3. **Progressive enhancement** — Halaman harus tetap berfungsi tanpa JS; HTMX menambah interaktivitas.
4. **Fragment first** — Setiap fitur interaktif dimulai dari pertanyaan: "HTML fragment apa yang dikembalikan server?"
5. **Minimal JS** — Gunakan `hx-on` atau Vanilla JS hanya untuk hal yang benar-benar tidak bisa dilakukan HTMX.

---

## Panduan Detail

Isi lengkap dipecah per topik agar hanya bagian yang relevan dibaca. Buka file sesuai kebutuhan:

| File | Bagian | Baca saat |
|---|---|---|
| `references/setup.md` | 2. Setup; 3. Atribut Inti; 4. Swap Strategies; 5. Trigger Patterns; 6. Pattern: CRUD dengan HTMX + Django; 7. Pattern: Live Search | mengerjakan topik tersebut |
| `references/pattern-infinite-scroll.md` | 8. Pattern: Infinite Scroll; 9. Pattern: Modal Dialog; 10. Pattern: Form Validation Real-time; 11. Response Headers — Server Control; 12. Loading States; 13. CSRF di HTMX; 14. Event System | mengerjakan topik tersebut |
| `references/pola-notifikasi-toast.md` | 15. Pola Notifikasi / Toast; 16. Out-of-Band Swaps (OOB); 18. Anti-Pattern — Hindari Ini | mengerjakan topik tersebut |

## 17. Checklist Sebelum Deploy

- [ ] `django-htmx` terinstall dan middleware aktif
- [ ] CSRF dikirim di semua non-GET request (via meta tag atau `{% csrf_token %}`)
- [ ] Semua POST view mengembalikan status `422` jika form invalid (bukan `200`)
- [ ] DELETE/PATCH/PUT dikonfigurasi di server Django (`require_http_methods`)
- [ ] Fragment template diawali `_` (konvensi penamaan)
- [ ] Loading indicator ada di setiap action yang butuh waktu
- [ ] Tidak ada logic di template — hanya display
- [ ] Response error ditangani (`htmx:responseError`)
- [ ] OOB digunakan untuk update counter/badge yang terpisah dari target utama
- [ ] Tidak menggunakan `hx-boost` di link yang butuh full page reload

---
