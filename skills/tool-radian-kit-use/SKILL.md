---
name: tool-radian-kit-use
description: >-
  Pakai radian-kit untuk merakit proyek dan komponen (Django, FastAPI, Flutter)
  lewat MCP (jalur utama) atau CLI (cadangan): cari komponen di katalog,
  rencanakan, minta konfirmasi manusia, pasang, lalu verifikasi, tanpa menulis
  ulang boilerplate. Pakai saat proyek punya kit.yaml atau kit.lock.toml, saat
  user menyebut radian-kit, kit init, kit add, "pasang komponen", "buat proyek
  dari template", atau saat tool MCP radian-kit (search_objects, plan_project,
  apply_project) tersedia. Bukan untuk membuat objek katalog baru (pakai
  tool-radian-kit-author) dan bukan untuk tiket RAKIT (pakai tool-rakit).
metadata:
  version: "1.0.0"
  status: active
  domain: tool
  type: tool
  phase: build
  roles: "developer, architect, lead-agent"
  tags: "radian-kit, mcp, cli, scaffolding, katalog"
  inputs: "Direktori proyek (kosong, berisi blueprint, atau proyek berjalan dengan kit.yaml), kebutuhan template atau komponen, dan pilihan parameter/preset"
  outputs: "Rencana pemasangan yang disetujui manusia, komponen terpasang pada Isolated Registry, kit.lock.toml terbarui, serta laporan hasil verify_project"
  dependencies: "radian-kit CLI (kit) atau MCP Server lokal (kit mcp)"
  limitations: "Hanya merakit fondasi dan komponen kode; tidak mengelola tiket, lease, atau gerbang mutu (itu tugas RAKIT), dan tidak membuat objek katalog baru (pakai tool-radian-kit-author)"
  example: "Pasang komponen @official/auth-rbac ke proyek Django ini lewat MCP radian-kit, tampilkan rencana dulu sebelum apply"
  last-reviewed: "2026-12-25"
---

# Tool: Pakai radian-kit

`radian-kit` merakit fondasi dan komponen kode secara deterministik dan lokal (Django, FastAPI, Flutter). Bukan manajer tiket (itu RAKIT) dan bukan pembuat objek katalog (itu `tool-radian-kit-author`).

## Prinsip

1. **Katalog dulu, tulis sendiri belakangan.** Sebelum menulis auth, modal CRUD, toast, audit, pengaturan, CI, dst., cari di katalog terlebih dahulu. Tulis manual hanya bila memang tidak ada.
2. **Plan, konfirmasi, apply.** Jangan memasang atau mengubah komponen tanpa rencana yang sudah dilihat dan disetujui manusia.
3. **Jangan edit registry terkelola secara manual.** Berkas yang Anda ubah dilindungi `upgrade`, tetapi jangan menyunting registry terkelola (`config/kit_*.py`, `app/kit_registry.py`, `lib/kit/*.dart`) selain lewat `add`/`remove`.
4. **Verifikasi setelah setiap perubahan.** Jalankan `verify` lalu jalankan tes proyek sendiri dan laporkan hasilnya apa adanya.
5. **Rahasia tetap aman.** Jangan membaca atau menulis `.env`; isi hanya `.env.sample`. Kunci env komponen mengacu pada kontrak `env_keys`.

## Jalur utama: MCP (`kit mcp`, stdio, 6 tool, tanpa shell)

Pasang sekali di klien AI: `claude mcp add --scope user radian-kit -- kit mcp` (tanpa instalasi global: `uv run --no-sync --directory <folder-radian-kit> kit mcp`).

Urutan kerja:

1. `search_objects` lalu `get_object_info` untuk memahami parameter, prasyarat, kontrak env, dan berkas yang disentuh.
2. `plan_project` menghasilkan `plan_id` dan ringkasan perubahan tanpa menyentuh disk. **Tampilkan ringkasan ke user dan tunggu persetujuan.**
3. `apply_project` dengan `plan_id` yang sama, hanya setelah user menyetujui.
4. `verify_project` lalu laporkan hasil apa adanya (`healthy` / `perlu perhatian`).
5. `get_design_md` untuk membaca `DESIGN.md` dan token desain proyek sebelum menulis UI.

Detail lengkap konfigurasi dan pemecahan masalah MCP ada di `references/mcp.md`.

## Cadangan: CLI (`kit ...`)

Pakai CLI bila agen tidak mendukung MCP, untuk skrip/CI, atau untuk operasi yang belum tersedia di MCP (`eject`, `pin`, `unpin`, `rollback`, `validate`, `detach`). Selalu pratinjau dengan `--dry-run` bila tersedia. Detail perintah dan contoh alur ada di `references/cli.md`.

## Pilih jalur

| Kebutuhan | Pakai |
|---|---|
| Cari, rencanakan, pasang, verifikasi | MCP |
| Agen tanpa MCP, skrip, CI | CLI |
| Upgrade objek terpasang | MCP atau CLI |
| `eject`, `pin`, `unpin`, `rollback`, `validate`, `detach` | CLI |

## Checklist

- [ ] Katalog dicari sebelum menulis boilerplate baru
- [ ] Rencana (`plan_project` atau `--dry-run`) ditunjukkan dan disetujui sebelum `apply`
- [ ] `verify` dijalankan sesudah pemasangan dan dilaporkan jujur
- [ ] Tidak menyentuh `.env*`; registry terkelola tidak diedit tangan
- [ ] Pembuatan objek katalog baru diarahkan ke `tool-radian-kit-author`

## Keluaran akhir (serah terima)

```yaml
radian_kit_use:
  jalur: "mcp|cli"
  objek_dipasang: ["@ns/slug"]
  plan_dikonfirmasi: true|false
  verify: "healthy|perlu_perhatian|gagal"
  catatan: ""
```
