---
name: tool-rakit-status
description: >-
  Tampilkan status proyek RAKIT: proyek aktif, token dan koneksi, tiket yang
  sedang dipegang, dan progres to-do di TASKS.md beserta langkah berikutnya, lewat
  MCP rakit_status atau scripts/rakit_probe.py (CLI tidak punya perintah status).
  Pakai saat user mengetik /rakit-status atau /tool-rakit-status, bertanya "status
  RAKIT", "tiket apa yang aktif", "progres tiket", atau sebelum melanjutkan
  pekerjaan di proyek RAKIT. Bukan untuk status proyek tanpa RAKIT (pakai
  doc-project-status).
metadata:
  version: "2.1.0"
  status: active
  domain: tool
  type: tool
  phase: any
  roles: "developer, lead-agent, product-owner"
  tags: "rakit, status, progress, ticket"
  inputs: "workspace RAKIT"
  outputs: "laporan status ringkas"
  requires: "tool-rakit"
  next: ""
  dependencies: "rakit-cli (diverifikasi pada 3.3.5): MCP rakit_status atau tool-rakit/scripts/rakit_probe.py"
  limitations: "Hanya membaca status lokal; tidak menghubungi server. Status tiket di server (READY, UAT_REVIEW, DONE) hanya tampak lewat rakit next, rakit verify, atau Web Console."
  example: "/tool-rakit-status"
  last-reviewed: "2026-12-03"
---

# RAKIT: Status

> **Pagar rahasia:** jangan membuka, mengutip, mencetak, atau mengirim `.env*`, `*.pem`, `*.key`, token, folder `secrets/`, dan `.rakit/workspace.json` (memuat token API), termasuk saat mencari konteks. Lihat `tool-rakit`.

1. **Ambil data lokal** (tanpa server): MCP `rakit_status`, atau
   `python3 <folder skill tool-rakit>/scripts/rakit_probe.py` bila MCP tidak ada. **Tidak ada**
   perintah `rakit status` di CLI; jangan menjalankannya. Jangan membuka `.rakit/workspace.json`
   (memuat token); skrip hanya melaporkan token sebagai ada/tidak.
2. Bila MCP menjawab `WORKSPACE_NOT_INITIALIZED` atau probe menunjukkan `bound: false`:
   laporkan bahwa workspace belum terikat (`rakit init` butuh persetujuan user).
3. Opsional, bila ingin tahu tiket siap pakai: `rakit_list_ready_tickets` / `rakit next`
   (menghubungi server; luring dilaporkan apa adanya).
4. Laporkan dalam tabel:

| Item | Nilai |
|---|---|
| Proyek | <slug> |
| Token | terpasang / belum |
| Tiket aktif | <KEY> (atau "belum ada") |
| PROMPT.md | ada / belum |
| Progres | <selesai>/<total> (<persen>%), dari seluruh TASKS.md |
| To-do berikutnya | <butir terbuka pertama> |
| Verifikasi terkonfigurasi | lint / test / e2e: ya atau tidak |

Progres dihitung dari **semua** kotak centang di TASKS.md, bukan hanya milik tiket aktif; sebutkan
ini bila TASKS.md memuat banyak tiket. Status lease dan tiket di server tidak diketahui dari
data lokal: jangan menyebutnya "terhubung". Cara memastikan lease: `rakit heartbeat`.

5. Sarankan langkah berikutnya: tiket aktif kosong → `rakit next` lalu `tool-rakit-claim-ticket`
   (dengan persetujuan user); to-do terbuka → lanjutkan; semua selesai → `tool-rakit-verify`.

## Checklist

- [ ] Data dari MCP atau `rakit_probe.py`, bukan dari perintah yang tidak ada
- [ ] Token tidak dicetak; workspace.json tidak dibuka
- [ ] Hal yang tidak diketahui dari data lokal disebut tidak diketahui

## Keluaran akhir (serah terima)

```yaml
rakit_status:
  bound: true|false
  project: "<slug>"
  active_ticket: "<KEY>|tidak ada"
  progress: "<selesai>/<total>"
  token_configured: true|false
  next: "<langkah>"
```
