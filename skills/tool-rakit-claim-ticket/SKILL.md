---
name: tool-rakit-claim-ticket
description: >-
  Klaim (lease) tiket dari backlog RAKIT ke workspace lokal, buat
  .rakit/PROMPT.md, pahami pagar direktori dan acceptance criteria, lalu mulai
  mengerjakan dengan test. Pakai saat user mengetik /rakit diikuti kunci tiket,
  /rakit-claim-ticket, atau "kerjakan tiket W-001" di proyek RAKIT. Bukan
  untuk membuat tiket baru (pakai tool-rakit-new-task).
metadata:
  version: "2.0.1"
  status: active
  domain: tool
  type: tool
  phase: build
  roles: "developer, lead-agent"
  tags: "rakit, ticket, lease, tdd"
  inputs: "kunci tiket (mis. W-001)"
  outputs: ".rakit/PROMPT.md, rencana di TASKS.md, mulai implementasi"
  requires: "tool-rakit"
  next: "tool-rakit-sync-progress, tool-rakit-verify"
  dependencies: "RAKIT MCP/CLI; kunci tiket"
  limitations: "Tidak memilih tiket sendiri tanpa persetujuan"
  example: "Kerjakan tiket W-001"
  last-reviewed: "2026-11-28"
---

# RAKIT: Klaim Tiket

> **Pagar rahasia:** jangan membuka, mengutip, atau mengirim `.env*`, `*.pem`, `*.key`,
> token, atau folder `secrets/`, termasuk saat mencari konteks. Lihat `tool-rakit`.

1. **Kunci tiket**: ambil dari permintaan user. Jika tidak ada, tanyakan; jangan memilih
   tiket sendiri tanpa persetujuan.
2. **Klaim**: MCP `rakit_claim_ticket` dengan `{"ticket_key": "<KEY>"}`, atau CLI
   `rakit start <KEY>`. Jika tiket sedang di-lease pihak lain, berhenti dan laporkan.
3. **Prompt**: pastikan `.rakit/PROMPT.md` ada; jika belum, `rakit prompt <KEY>`.
4. **Pahami dan konfirmasi** ke user dalam satu ringkasan:
   kunci + judul, `allowed_paths` / `forbidden_paths`, dan acceptance criteria
   (Given/When/Then).
5. **Rencana**: tulis to-do rinci di `TASKS.md` (satu baris per langkah yang bisa diverifikasi).
6. **Kerjakan** dengan TDD di jalur yang diizinkan: test dulu untuk setiap AC, lalu kode.
7. Sinkron progres setelah to-do pertama selesai (`tool-rakit-sync-progress`).

Jika AC ambigu atau pagar tidak cukup untuk menyelesaikan tiket, gunakan
`tool-rakit-ask-human` sebelum menulis kode.
