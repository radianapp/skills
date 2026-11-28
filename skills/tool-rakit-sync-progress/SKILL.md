---
name: tool-rakit-sync-progress
description: >-
  Sinkronkan progres to-do TASKS.md ke server/Web Console RAKIT dengan catatan
  singkat, setelah menyensor rahasia; bila luring, event masuk antrean lokal
  yang idempoten. Pakai saat to-do tiket RAKIT selesai, saat user mengetik
  /rakit-sync-progress, atau meminta "update progres ke RAKIT". Bukan untuk
  mengubah status tiket ke QA (pakai tool-rakit-verify).
metadata:
  version: "2.0.1"
  status: active
  domain: tool
  type: tool
  phase: build
  roles: "developer, lead-agent"
  tags: "rakit, progress, sync"
  inputs: "TASKS.md; catatan progres (opsional)"
  outputs: "progres tersinkron; ringkasan persentase"
  requires: "tool-rakit"
  dependencies: "RAKIT MCP/CLI; TASKS.md"
  limitations: "Tidak mengubah status ke QA"
  example: "Sinkronkan progres tiket ke RAKIT"
  last-reviewed: "2026-11-28"
---

# RAKIT: Sinkron Progres

> **Pagar rahasia:** jangan membuka, mengutip, atau mengirim `.env*`, `*.pem`, `*.key`,
> token, atau folder `secrets/`, termasuk saat mencari konteks. Lihat `tool-rakit`.

1. Pastikan to-do yang benar-benar selesai bertanda `[x]` di `TASKS.md`. Jangan menandai
   yang belum diverifikasi (test belum lulus = belum selesai).
2. Susun catatan 1–2 kalimat: apa yang selesai dan bukti singkat (mis. "serializer +
   12 test lulus"). **Sensor** token, password, URL internal bertoken, dan data pribadi.
3. Kirim: MCP `rakit_sync_progress`, atau `rakit sync --note "<catatan>"`.
4. Laporkan ke user: persentase progres, status sinkron (terkirim / antre luring), dan
   to-do berikutnya.
