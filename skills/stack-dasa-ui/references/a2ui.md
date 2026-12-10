# Dasa UI v3: A2UI v2

A2UI (Agent-to-User Interface) adalah protokol agar agen AI **mendeklarasikan** UI dalam
JSON, lalu klien merendernya dengan komponen Dasa UI. Agen tidak pernah mengirim HTML atau
JavaScript mentah.

## Apa yang dibawa v3 (dan apa yang tidak)

Folder `v3/` hanya berisi:

- `a2ui-v2-schema.json` (versi skema `2.0.0`): 4 komponen agentik baru.
- `css/a2ui.css` (juga sudah tergabung di `styles.css`): gaya untuk keempatnya.

Folder `v3/` **tidak** berisi runtime/renderer, `catalog.json`, atau `mapping.json`. Pesan dasar
(`createSurface`, `updateComponents`, `updateDataModel`, `deleteSurface`), katalog dasar, dan
runtime renderer berasal dari paket A2UI v1.0 di `v2/a2ui/`. Jadi untuk surface yang dirender
otomatis, proyek memuat runtime v2 bersama gaya v3, dan renderer harus dipetakan ke 4 komponen di
bawah (pemetaan itu belum ada di v3; verifikasi atau tulis sendiri, jangan dianggap tersedia).
Bila tidak memakai renderer, 4 komponen bisa ditulis langsung sebagai markup.

## Empat komponen A2UI v2

| Komponen (`type`) | Properti | Markup / kelas v3 |
|---|---|---|
| `ProgressState` | `label` (wajib), `step`, `totalSteps` | `.ai-progress` > `.ai-dot` + teks. Menggantikan spinner generik dengan status spesifik |
| `ConfirmationCard` | `title`, `parameters[{label,value}]`, `confirmLabel`, `actionId` (wajib); `severity` (`warning`/`danger`/`info`), `cancelLabel` (default "Batalkan") | `.a2ui-confirm` > judul + `.a2ui-params` (`.a2ui-param__k`, `.a2ui-param__v`) + `.ai-actions` berisi tombol. Persetujuan manusia sebelum aksi yang tak bisa dibalik |
| `LivingLayout` | `headline` (wajib), `badge`, `summary`, `metrics[]`, `citations[{label,url?}]` | `.living-layout` (garis kiri aksen) + `.citation-row` > `button.citation-chip` |
| `ResultActionBar` | `actions[]`: `refine`, `retry`, `undo`, `manual_fallback` | `.ai-actions` berisi tombol `btn--sm` |

Pola chat: `.chat-layout` > `.chat-sidebar` (`.chat-prompt-chip`) + `.chat-main` > `.chat-stream`
(`.msg-user`, `.msg-ai`) + `.chat-composer`.

## Aturan keamanan

- Agen hanya boleh memakai komponen yang terdaftar (4 di atas + katalog dasar yang dipakai).
- Validasi pesan di backend sebelum diteruskan ke klien; tolak komponen atau `type` tak dikenal.
- `ConfirmationCard`: aksi benar-benar dijalankan hanya setelah backend menerima `actionId` dari
  klik pengguna dan memeriksa ulang izin; kartu bukan otorisasi. `parameters` yang ditampilkan
  harus sama dengan yang akan dieksekusi.
- `citations[].url`: validasi skema (`https:` atau path relatif), tolak `javascript:`. Sisipkan
  teks dengan `textContent`, bukan `innerHTML`.
- Jangan memasukkan data rahasia ke data model yang dikirim ke browser.
- Catat versi skema (`2.0.0`) dan protokol dasar yang dipakai agen.
