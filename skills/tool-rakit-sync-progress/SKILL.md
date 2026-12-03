---
name: tool-rakit-sync-progress
description: >-
  Sinkronkan progres to-do TASKS.md ke server/Web Console RAKIT dengan catatan
  singkat lewat rakit sync, setelah menyensor rahasia; bila luring, event masuk
  antrean lokal yang idempoten. Pakai saat to-do tiket RAKIT selesai, saat user
  mengetik /rakit-sync-progress, atau meminta "update progres ke RAKIT". Bukan
  untuk mengajukan tiket ke QA (pakai tool-rakit-verify).
metadata:
  version: "2.1.0"
  status: active
  domain: tool
  type: tool
  phase: build
  roles: "developer, lead-agent"
  tags: "rakit, progress, sync, lease"
  inputs: "TASKS.md; catatan progres (opsional)"
  outputs: "progres tersinkron; status sinkron; ringkasan persentase"
  requires: "tool-rakit"
  next: "tool-rakit-verify"
  dependencies: "rakit-cli (diverifikasi pada 3.3.5): rakit sync; TASKS.md; token API"
  limitations: "Tidak mengubah status ke QA. MCP rakit_sync_progress tidak mengirim ke server; hanya rakit sync yang mengirim."
  example: "Sinkronkan progres tiket ke RAKIT"
  last-reviewed: "2026-12-03"
---

# RAKIT: Sinkron Progres

> **Pagar rahasia:** jangan membuka, mengutip, mencetak, atau mengirim `.env*`, `*.pem`, `*.key`, token, folder `secrets/`, dan `.rakit/workspace.json` (memuat token API), termasuk saat mencari konteks. Lihat `tool-rakit`.

1. Pastikan to-do yang benar-benar selesai bertanda `[x]` di `TASKS.md`. Jangan menandai yang belum
   diverifikasi (test belum lulus = belum selesai).
2. Susun catatan 1–2 kalimat: apa yang selesai dan bukti singkat (mis. "serializer + 12 test
   lulus"). Catatan Markdown panjang: tulis ke berkas dan pakai `--note-file`. **Sensor** token,
   password, URL internal bertoken, dan data pribadi. Penyensoran otomatis RAKIT mengenali pola
   `token|api_key|secret|password = nilai`, `ghp_...`, dan `sk-...`; selain itu jangan mengandalkannya.
3. Kirim dengan **CLI**: `rakit sync --note "<catatan>"`. MCP `rakit_sync_progress` hanya menyusun
   muatan dan **tidak mengirim ke server**; jangan melaporkan "tersinkron" hanya dari pemanggilan itu.
   Pemakaian token LLM nyata (bukan perkiraan) bisa ikut: `--input-tokens`, `--output-tokens`,
   `--model`, `--provider`.
4. **Baca keluaran, bukan kode keluar** (`rakit sync` selalu keluar 0, juga saat luring):

| Kunci | Nilai | Arti |
|---|---|---|
| `progress_sync_status` | `synced_to_server` | Terkirim |
| | `no_token` / `http_401` / `http_403` | Tidak terkirim; `rakit token` lalu minta user memperbarui |
| | `offline` / `http_<kode lain>` | Tidak terkirim; event tetap di antrean luring lokal (idempoten) |
| `server_sync_status` | `synced` / `offline` / `no_token` / `unauthorized` | Sinkron dua arah (tiket DONE di server) |
| `lease_heartbeat` | `lease_renewed` / `lease_lost` / `offline` | `lease_lost`: berhenti dan tanya user |

5. **Sinkron dua arah**: `rakit sync` dapat **menulis TASKS.md** (mencentang butir yang sudah DONE di
   server). Periksa `git diff TASKS.md` setelahnya dan sebutkan ke user bila ada perubahan
   (`synced_done_tasks`).
6. Progres dihitung dari **seluruh** TASKS.md (semua `- [ ]` dan `- [x]`), bukan per tiket.
7. Laporkan ke user: persentase, status sinkron (terkirim / antre luring / ditolak), status lease,
   dan to-do berikutnya.

## Checklist

- [ ] Hanya to-do yang terverifikasi yang `[x]`
- [ ] Catatan bebas rahasia
- [ ] Dikirim dengan `rakit sync`, status dibaca dari `progress_sync_status`
- [ ] Perubahan TASKS.md dari sinkron dua arah dilaporkan

## Keluaran akhir (serah terima)

```yaml
rakit_sync:
  progress: "<selesai>/<total> (<persen>%)"
  progress_sync_status: "synced_to_server|no_token|ditolak|antre luring"
  lease: "lease_renewed|lease_lost|offline"
  tasks_md_changed_by_sync: true|false
  next_todo: "<butir>"
```
