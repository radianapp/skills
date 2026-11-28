---
name: tool-rakit-status
description: >-
  Tampilkan status proyek RAKIT: proyek aktif, koneksi server, tiket yang sedang
  di-lease, dan progres to-do di TASKS.md beserta langkah berikutnya. Pakai saat
  user mengetik /rakit-status atau /tool-rakit-status, bertanya "status RAKIT",
  "tiket apa yang aktif", "progres tiket", atau sebelum melanjutkan pekerjaan di
  proyek RAKIT. Bukan untuk status proyek tanpa RAKIT.
metadata:
  version: "2.0.1"
  status: active
  domain: tool
  type: tool
  phase: any
  roles: "developer, lead-agent, product-owner"
  tags: "rakit, status, progress, ticket"
  inputs: "workspace RAKIT"
  outputs: "laporan status ringkas"
  requires: "tool-rakit"
  dependencies: "RAKIT MCP/CLI"
  limitations: "Hanya membaca status"
  example: "/tool-rakit-status"
  last-reviewed: "2026-11-28"
---

# RAKIT: Status

> **Pagar rahasia:** jangan membuka, mengutip, atau mengirim `.env*`, `*.pem`, `*.key`,
> token, atau folder `secrets/`, termasuk saat mencari konteks. Lihat `tool-rakit`.

1. Panggil MCP `rakit_status`; jika MCP tidak tersedia jalankan `rakit status`.
   Jika keduanya gagal, laporkan bahwa status tidak bisa dibaca beserta pesan errornya.
2. Baca `TASKS.md` untuk menghitung to-do selesai (`[x]`) dan total.
3. Laporkan dalam tabel:

| Item | Nilai |
|---|---|
| Proyek | <slug> |
| Koneksi server | terhubung / luring (antrean lokal) |
| Tiket aktif | <KEY> - <judul> |
| Progres | <selesai>/<total> (<persen>%) |
| To-do berikutnya | <1–3 butir terbuka teratas> |

4. Sarankan langkah berikutnya: klaim tiket (`tool-rakit-claim-ticket`) jika belum ada
   tiket aktif, lanjutkan to-do, atau `tool-rakit-verify` jika semua to-do selesai.
