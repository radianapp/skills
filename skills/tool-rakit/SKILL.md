---
name: tool-rakit
description: >-
  Panduan kerja agen di proyek yang dikelola orkestrator RAKIT: prinsip
  eksekusi, siklus tiket dari ide sampai rilis, gerbang mutu G1 (spesifikasi),
  G2 (QA/UAT), G3 (rilis produksi), pemakaian tool MCP rakit_* dan CLI rakit,
  serta peta perintah ke skill lain. Pakai saat workspace berisi folder .rakit/
  atau TASKS.md RAKIT, user menyebut RAKIT, tiket RAKIT, Web Console RAKIT,
  perintah /rakit, atau saat tool MCP rakit_* tersedia. Bukan untuk proyek tanpa
  RAKIT; untuk PRD, user story, dan ADR biasa pakai skill product-* dan arch-*.
metadata:
  version: "2.0.0"
  status: active
  domain: tool
  type: tool
  phase: any
  roles: "developer, lead-agent, product-owner, qa-engineer"
  tags: "rakit, orchestrator, ticket, mcp, quality-gate, workflow"
  inputs: "workspace dengan .rakit/ atau koneksi MCP RAKIT; kunci tiket (opsional)"
  outputs: "tindakan nyata via MCP/CLI RAKIT, TASKS.md, artefak dokumen sesuai gerbang"
  next: "tool-rakit-status, tool-rakit-claim-ticket, tool-rakit-new-task"
  dependencies: "Orkestrator RAKIT (MCP rakit_* atau CLI rakit)"
  limitations: "Tidak berguna di proyek tanpa RAKIT"
  example: "Lanjutkan pekerjaan dari RAKIT"
  last-reviewed: "2026-11-28"
---

# RAKIT: Panduan Kerja Agen

RAKIT adalah orkestrator yang mengelola backlog tiket, lease tiket ke workspace,
progres, eskalasi ke manusia, dan gerbang mutu. Skill ini adalah pintu masuk; setiap
perintah punya skill sendiri (`tool-rakit-*`), sedangkan isi dokumen (PRD, user story,
ADR, desain) memakai skill generik.

## Prinsip

1. **Tindakan nyata, bukan simulasi.** Saat diminta klaim tiket, sinkron progres, atau
   menjalankan test, panggil tool MCP (`rakit_*`) atau CLI `rakit` yang sebenarnya.
   Melaporkan hasil yang tidak benar-benar dijalankan merusak kepercayaan pada papan tiket.
2. **G1 sebelum kode (no ghost code).** Jangan menulis kode fitur sebelum tiket diklaim
   dan acceptance criteria Given/When/Then di `.rakit/PROMPT.md` dipahami.
3. **Tetap di pagar.** Ubah file hanya di `allowed_paths` tiket; jangan sentuh
   `forbidden_paths`. Jika perlu keluar pagar, eskalasi (`tool-rakit-ask-human`).
4. **Tanpa kebocoran rahasia.** Jangan membaca, mengubah, atau mengirim `.env*`, `*.pem`,
   `*.key`, token, atau folder `secrets/`. Sensor data sensitif sebelum mengirim progres
   atau pertanyaan ke server.
5. **Test sebelum G2.** Logika bisnis dan perbaikan bug disertai test yang lulus sebelum
   tiket diajukan ke verifikasi.
6. **Ragu = tanya.** Konflik arsitektur, kebutuhan ambigu, atau kebutuhan kredensial
   dieskalasi, bukan diasumsikan.

## Siklus dan Peta Skill

| Tahap | Skill | Artefak / aksi RAKIT |
|---|---|---|
| Ide → kebutuhan | `product-prd` | `docs/prd/<fitur>.md`; untuk RAKIT tambahkan section `allowed_paths` (lihat di bawah) |
| Kebutuhan → story | `product-user-story` | Story + AC Given/When/Then |
| Desain | `arch-design`, `arch-adr`, `design-wireframe-spec` | Desain, ADR, spesifikasi layar |
| Daftarkan pekerjaan | `tool-rakit-new-task` | `TASKS.md` + draf tiket di backlog |
| Mulai kerja | `tool-rakit-claim-ticket` | Lease tiket, `.rakit/PROMPT.md` |
| Selama kerja | `tool-rakit-sync-progress`, `tool-rakit-status`, `tool-rakit-ask-human` | Progres, status, eskalasi |
| G2 QA | `tool-rakit-verify`, `tool-rakit-uat` | Lint, test, `rakit verify`, rencana UAT + flow E2E |
| G3 rilis | `tool-rakit-release` | SemVer, CHANGELOG, artefak, kesiapan produksi |

## Gerbang Mutu

| Gerbang | Lolos jika |
|---|---|
| **G1 Spec** | PRD Approved; story dengan AC Given/When/Then; `allowed_paths` jelas; ADR untuk keputusan besar sudah Accepted |
| **G2 QA/UAT** | Semua to-do tiket di `TASKS.md` `[x]`; lint bersih; test lulus; `rakit verify` lulus; rencana UAT tersedia untuk perubahan yang terlihat user |
| **G3 Rilis** | Semua tiket rilis lolos G2; audit keamanan tanpa temuan terbuka; versi dinaikkan; CHANGELOG diperbarui; artefak build terverifikasi |

## Tambahan Dokumen untuk Proyek RAKIT

Saat memakai `product-prd` di proyek RAKIT, tambahkan sub-section di section
**5. Scope** (tanpa mengubah struktur template):

```markdown
### Allowed Paths (RAKIT)
- allowed: <folder/modul yang boleh diubah>
- forbidden: <folder yang tidak boleh disentuh>
```

## MCP atau CLI

| Kebutuhan | MCP | CLI |
|---|---|---|
| Status | `rakit_status` | `rakit status` |
| Klaim tiket | `rakit_claim_ticket` | `rakit start <KEY>`; prompt: `rakit prompt <KEY>` |
| Sinkron progres | `rakit_sync_progress` | `rakit sync --note "<catatan>"` |
| Eskalasi | `rakit_ask_human` | - |
| Daftarkan to-do | - | `rakit scan --persist` |
| Verifikasi G2 | - | `rakit verify` |

Utamakan MCP bila tersedia; gunakan CLI bila MCP tidak terhubung. Jika keduanya tidak
tersedia, katakan dengan jelas dan jangan berpura-pura sudah menjalankan.

## Alur "Lanjutkan Pekerjaan dari RAKIT"

1. `rakit_status` → proyek dan tiket aktif.
2. Pastikan `.rakit/PROMPT.md` ada; jika belum, klaim atau buat prompt tiketnya.
3. Baca `allowed_paths`, `forbidden_paths`, dan acceptance criteria.
4. Pastikan to-do di `TASKS.md` rinci; tambahkan bila perlu.
5. Kerjakan di jalur yang diizinkan, dengan test.
6. Sinkron progres berkala; eskalasi bila terhambat.
7. Selesai → `tool-rakit-verify`.

## Nama Perintah Lama

Perintah `/rakit-status`, `/rakit-claim-ticket`, `/rakit-sync-progress`, `/rakit-ask-human`,
`/rakit-new-task`, `/rakit-verify`, `/rakit-uat`, `/rakit-release` kini menjadi skill
`tool-rakit-<nama>`. `/rakit-prd`, `/rakit-user-story`, `/rakit-adr`, `/rakit-db-design`,
dan `/rakit-proto` digantikan skill generik pada tabel Siklus.
