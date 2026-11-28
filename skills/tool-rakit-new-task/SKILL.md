---
name: tool-rakit-new-task
description: >-
  Rumuskan tiket atau task baru untuk RAKIT dari ide atau user story: judul,
  acceptance criteria Given/When/Then, pagar direktori (allowed_paths), to-do di
  TASKS.md, lalu daftarkan ke backlog RAKIT. Pakai saat user mengetik
  /rakit-new-task, "buat tiket RAKIT", "daftarkan story ke backlog RAKIT", atau
  setelah user story siap dikerjakan di proyek RAKIT. Bukan untuk menulis PRD
  atau user story lengkap (pakai product-prd dan product-user-story).
metadata:
  version: "2.0.1"
  status: active
  domain: tool
  type: tool
  phase: define
  roles: "product-owner, developer, lead-agent"
  tags: "rakit, ticket, backlog, acceptance-criteria"
  inputs: "ide atau user story (US-xxx); modul terkait"
  outputs: "to-do di TASKS.md; draf tiket di backlog RAKIT"
  requires: "tool-rakit"
  next: "tool-rakit-claim-ticket"
  dependencies: "RAKIT CLI (rakit scan); user story (ideal)"
  limitations: "Bukan pengganti PRD atau user story"
  example: "Daftarkan US-003 ke backlog RAKIT"
  last-reviewed: "2026-11-28"
---

# RAKIT: Tiket Baru

> **Pagar rahasia:** jangan membuka, mengutip, atau mengirim `.env*`, `*.pem`, `*.key`,
> token, atau folder `secrets/`, termasuk saat mencari konteks. Lihat `tool-rakit`.

1. **Sumber**: jika ada user story, ambil judul, AC, dan FR-nya. Jika hanya ide, gali
   seperlunya (tujuan, user, hasil yang diharapkan); untuk fitur besar sarankan
   `product-prd` dulu.
2. **Satu tiket = satu hasil yang bisa diuji.** Pecah bila lebih dari satu fokus.
3. **Acceptance criteria** Given/When/Then, bisa dijawab ya/tidak.
4. **Pagar**: `allowed_paths` sesempit mungkin untuk menyelesaikan tiket;
   `forbidden_paths` untuk area sensitif (konfigurasi produksi, rahasia, migrasi lama).
5. **TASKS.md**: tambahkan blok tiket berisi judul, rujukan story, AC, pagar, dan to-do.
6. **Daftarkan**: `rakit scan --persist` agar draf tiket masuk backlog. Laporkan kunci
   tiket yang terbentuk, atau pesan error bila gagal.
