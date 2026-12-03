---
name: tool-rakit-new-task
description: >-
  Rumuskan tiket atau task baru untuk RAKIT dari ide atau user story: judul,
  acceptance criteria Given/When/Then, pagar direktori (allowed_paths), to-do di
  TASKS.md, lalu daftarkan ke backlog RAKIT dengan pratinjau lebih dulu. Pakai saat
  user mengetik /rakit-new-task, "buat tiket RAKIT", "daftarkan story ke backlog RAKIT",
  atau setelah user story siap dikerjakan di proyek RAKIT. Bukan untuk menulis PRD
  atau user story lengkap (pakai product-prd dan product-user-story).
metadata:
  version: "2.1.0"
  status: active
  domain: tool
  type: tool
  phase: define
  roles: "product-owner, developer, lead-agent"
  tags: "rakit, ticket, backlog, acceptance-criteria"
  inputs: "ide atau user story (US-xxx); modul terkait"
  outputs: "to-do di TASKS.md; draf tiket di backlog RAKIT; laporan kunci tiket"
  requires: "tool-rakit"
  next: "tool-rakit-claim-ticket"
  dependencies: "rakit-cli (diverifikasi pada 3.3.5): rakit scan; user story (ideal); agent-ask-human"
  limitations: "Bukan pengganti PRD atau user story. rakit scan mengirim ke server hanya bila token dan URL terpasang; tidak ada perintah CLI untuk mengisi allowed_paths (diatur di Web Console atau tiket)."
  example: "Daftarkan US-003 ke backlog RAKIT"
  last-reviewed: "2026-12-03"
---

# RAKIT: Tiket Baru

> **Pagar rahasia:** jangan membuka, mengutip, mencetak, atau mengirim `.env*`, `*.pem`, `*.key`, token, folder `secrets/`, dan `.rakit/workspace.json` (memuat token API), termasuk saat mencari konteks. Lihat `tool-rakit`.

1. **Sumber**: jika ada user story, ambil judul, AC, dan FR-nya. Jika hanya ide, gali seperlunya
   (tujuan, user, hasil yang diharapkan) lewat `agent-ask-human`; untuk fitur besar sarankan
   `product-prd` dulu.
2. **Satu tiket = satu hasil yang bisa diuji.** Pecah bila lebih dari satu fokus.
3. **Acceptance criteria** Given/When/Then, bisa dijawab ya/tidak.
4. **Pagar**: `allowed_paths` sesempit mungkin; `forbidden_paths` untuk area sensitif (konfigurasi
   produksi, rahasia, migrasi lama). Tulis di blok tiket TASKS.md dan di PRD; pagar yang ditegakkan
   `rakit verify` berasal dari tiket di server, jadi pastikan tiket di Web Console memuatnya.
5. **TASKS.md**: tambahkan blok tiket (judul, rujukan story, AC, pagar) dengan to-do berbentuk
   `- [ ] <langkah yang bisa diverifikasi>`. Parser RAKIT menghitung **setiap** kotak centang di file
   (`- [ ]` atau `- [x]`), jadi jangan memakai kotak centang untuk hal lain di file ini.
6. **Pratinjau dulu**: `rakit scan --no-persist` (hanya memindai). Tampilkan ringkasan ke user.
7. **Daftarkan**: `rakit scan` (bawaan **menyimpan** draf ke BACKLOG server; `--persist` sudah
   bawaan). Baca kunci `status` dan kode keluar; laporkan kunci tiket yang terbentuk, atau pesan
   galat bila gagal. Tanpa token (`rakit token` menunjukkan `token_missing`), jangan mengaku
   terdaftar: katakan hanya TASKS.md lokal yang berubah.

Pindai melewati berkas rahasia dan folder tersembunyi (lihat `tool-rakit`); jangan memindahkan
rahasia ke TASKS.md.

## Checklist

- [ ] Satu tiket = satu hasil yang bisa diuji; AC Given/When/Then
- [ ] `allowed_paths` sempit dan `forbidden_paths` jelas
- [ ] Pratinjau `--no-persist` ditunjukkan sebelum menyimpan
- [ ] Status pendaftaran dilaporkan sesuai keluaran (bukan asumsi)

## Keluaran akhir (serah terima)

```yaml
rakit_new_task:
  tickets: ["<judul>"]
  todos_added: <angka>
  registered: "terdaftar|hanya lokal: <alasan>"
  ticket_keys: ["<KEY>"]
```
