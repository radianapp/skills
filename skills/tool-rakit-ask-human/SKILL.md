---
name: tool-rakit-ask-human
description: >-
  Jeda pekerjaan dan eskalasi ke manusia lewat RAKIT: status tiket menjadi
  NEEDS_HUMAN dan pertanyaan terkirim ke Web Console serta aplikasi mobile
  pengembang. Pakai saat agen menemukan kebutuhan ambigu, konflik arsitektur,
  kebutuhan kredensial, perubahan di luar allowed_paths, atau kegagalan sistem
  eksternal di tiket RAKIT, atau saat user mengetik /rakit-ask-human. Bukan
  untuk pertanyaan yang bisa dijawab dari dokumen proyek.
metadata:
  version: "2.0.1"
  status: active
  domain: tool
  type: tool
  phase: any
  roles: "developer, lead-agent"
  tags: "rakit, escalation, human-in-the-loop, blocker"
  inputs: "blocker dan opsi solusi"
  outputs: "tiket berstatus NEEDS_HUMAN; pertanyaan terkirim"
  requires: "tool-rakit"
  dependencies: "RAKIT MCP"
  limitations: "Hanya eskalasi; tidak menjawab sendiri"
  example: "Eskalasi: butuh kredensial API pihak ketiga"
  last-reviewed: "2026-11-28"
---

# RAKIT: Eskalasi ke Manusia

> **Pagar rahasia:** jangan membuka, mengutip, atau mengirim `.env*`, `*.pem`, `*.key`,
> token, atau folder `secrets/`, termasuk saat mencari konteks. Lihat `tool-rakit`.

1. **Cek dulu** PRD, story, ADR, dan `.rakit/PROMPT.md`: jika jawabannya sudah ada, jangan
   eskalasi. Cari di dokumen saja; file konfigurasi rahasia bukan sumber jawaban.
2. **Rumuskan pertanyaan** yang bisa dijawab cepat:
   - konteks satu kalimat (tiket, langkah yang terhambat),
   - 2–3 opsi dengan konsekuensi singkat,
   - rekomendasi agen.
   Tanpa rahasia, token, atau data pribadi.
3. **Kirim** via MCP `rakit_ask_human` dengan `{"question": "<teks>"}`. Jika MCP tidak
   tersedia, jangan mengaku sudah terkirim: tampilkan draf pertanyaan siap salin ke user
   dan sebutkan bahwa eskalasi belum tercatat di RAKIT.
4. **Berhenti** mengerjakan bagian yang terhambat. Bagian lain yang tidak bergantung
   boleh dilanjutkan; sebutkan ke user mana yang dilanjutkan.
5. Saat jawaban datang, catat keputusan (di tiket atau ADR bila berdampak arsitektur).
