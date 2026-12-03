# Dasa UI v2: A2UI v1.0

A2UI (Agent-to-User Interface) adalah protokol agar agen AI **mendeklarasikan** UI dalam
JSON, lalu klien merendernya dengan komponen Dasa UI. Agen tidak pernah mengirim HTML atau
JavaScript mentah.

## Kapan dipakai

- Panel AI di aplikasi yang perlu menampilkan form, tabel, statistik, atau dialog hasil agen.
- Bukan untuk halaman biasa yang ditulis developer (pakai markup Dasa UI langsung).

## Pesan

| Pesan | Fungsi |
|---|---|
| `createSurface` | Membuka area UI dengan `catalogId`, palet/tema, dan pohon komponen awal |
| `updateComponents` | Menambah atau memperbarui komponen |
| `updateDataModel` | Mengubah data lewat JSON Pointer tanpa merender ulang input aktif |
| `deleteSurface` | Menutup area UI |

- Binding data: `{ "@path": "/user/email" }`.
- Validasi: `checks` berisi `condition` (mis. `{ "@call": "email", ... }`) dan `message`.
- Aksi: `renderer.js` memancarkan `a2ui:action` (bubbles) dari tombol dengan
  `e.detail = { componentId, action }` **hanya bila renderer dipakai tanpa runtime**. Dengan
  runtime, klik tombol memanggil `runtime.dispatchAction(surfaceId, componentId, action)` dan
  tidak ada event DOM. Pilih salah satu jalur dan teruskan hasilnya ke backend (mis. view
  Django) yang membalas pesan baru untuk `processMessages`.
- Katalog dasar `v2/a2ui/catalog.json` (18 komponen): Text, Image, Icon, Video, AudioPlayer,
  Row, Column, List, Card, Tabs, Modal, Divider, Button, TextField, CheckBox, ChoicePicker,
  Slider, DateTimeInput. Ekstensi `v2/a2ui/dasa-extensions.json` (18 komponen, `extends`
  katalog dasar): Navbar, Sidebar, AppShell, Accordion, Dropdown, Avatar, Badge, Alert,
  Toast, EmptyState, Skeleton, Stat, Table, Pagination, Breadcrumb, Tooltip, Fieldset,
  Switch. Total 36. Skema dan contoh pesan ada di file JSON itu.

## File

```html
<link rel="stylesheet" href="/static/dasa/v2/styles.css">
<dasa-a2ui-surface id="ai-panel" mapping-url="/static/dasa/v2/a2ui/mapping.json"></dasa-a2ui-surface>
<!-- atribut yang diamati: palette, theme, device; mapping-url hanya dibaca saat memuat mapping -->
<script src="/static/dasa/v2/dasa-ui.js"></script>
<script src="/static/dasa/v2/a2ui/runtime.js"></script>
<script src="/static/dasa/v2/a2ui/functions.js"></script>
<script src="/static/dasa/v2/a2ui/renderer.js"></script>
<script src="/static/dasa/v2/a2ui/surface-element.js"></script>
```

Katalog untuk LLM: `v2/a2ui/catalog.json` + `v2/a2ui/dasa-extensions.json`.

## Aturan keamanan

- Agen hanya boleh memakai komponen yang terdaftar di katalog.
- Validasi pesan di backend sebelum diteruskan ke klien; tolak komponen tak dikenal.
- Jangan memasukkan data rahasia ke data model yang dikirim ke browser.
- Renderer menyisipkan teks dengan `textContent`, tetapi nilai seperti `href` dan `src` masuk lewat `setAttribute`; validasi skema URL (`https:`/path relatif) di backend, tolak `javascript:`. (Perilaku renderer dari ringkasan sumber; belum diuji.)
- File runtime lain (`runtime.js`, `functions.js`, `mapping.json`) belum diperiksa isinya.
- Catat versi protokol (0.9 vs 1.0) yang dipakai agen.
