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
- Aksi: klien memicu event `a2ui:action`; `e.detail` dikirim ke backend (mis. view Django),
  yang membalas pesan baru untuk `processMessages`.
- Komponen yang disebut di dokumentasi antara lain `TextField`, `ChoicePicker`,
  `DateTimeInput`, `Stat`, `Alert`, `Table`, `Pagination`, `Tabs`, `Accordion`, `Modal`
  (galeri berisi 36 komponen). Struktur lengkap tiap pesan: lihat `v2/a2ui/catalog.json`.

## File

```html
<link rel="stylesheet" href="/static/dasa/v2/styles.css">
<dasa-a2ui-surface id="ai-panel" mapping-url="/static/dasa/v2/a2ui/mapping.json"></dasa-a2ui-surface>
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
- Catat versi protokol (0.9 vs 1.0) yang dipakai agen.
