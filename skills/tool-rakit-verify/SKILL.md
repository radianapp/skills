---
name: tool-rakit-verify
description: >-
  Jalankan verifikasi lokal gerbang G2 RAKIT: cek to-do TASKS.md, lint, test,
  coverage, bukti uji, dan rakit verify, lalu ajukan tiket ke QA/UAT dengan laporan
  hasil yang jujur tentang asal bukti. Pakai saat implementasi tiket RAKIT selesai,
  saat user mengetik /rakit-verify, atau bertanya "siap QA?". Bukan untuk membuat
  rencana UAT (pakai tool-rakit-uat) atau rilis (tool-rakit-release).
metadata:
  version: "2.1.0"
  status: active
  domain: tool
  type: tool
  phase: verify
  roles: "developer, qa-engineer, lead-agent"
  tags: "rakit, quality-gate, g2, lint, test, evidence"
  inputs: "tiket aktif; perintah lint/test di rakit.yaml; bukti uji (opsional)"
  outputs: "hasil verifikasi; tiket berstatus siap QA atau daftar perbaikan"
  requires: "tool-rakit"
  next: "tool-rakit-uat"
  dependencies: "rakit-cli (diverifikasi pada 3.3.5): rakit verify; rakit.yaml (verification); qa-quality-gate"
  limitations: "Tidak membuat rencana UAT atau merilis. rakit verify tidak memeriksa kelengkapan to-do TASKS.md; itu dicek agen. Bukti dari --note/--log hanya berstatus reported."
  example: "Tiket W-001 sudah selesai, verifikasi G2"
  last-reviewed: "2026-12-03"
---

# RAKIT: Verifikasi G2

> **Pagar rahasia:** jangan membuka, mengutip, mencetak, atau mengirim `.env*`, `*.pem`, `*.key`, token, folder `secrets/`, dan `.rakit/workspace.json` (memuat token API), termasuk saat mencari konteks. Lihat `tool-rakit`.

1. **To-do**: semua to-do tiket di `TASKS.md` `[x]`. `rakit verify` **tidak** memeriksa ini (hanya
   butuh TASKS.md ada; kode keluar 2 bila tidak). Jika masih ada yang terbuka, berhenti dan sebutkan.
2. **Konfigurasi**: periksa `rakit.yaml` bagian `verification` (`python3 scripts/rakit_probe.py`
   dari skill `tool-rakit` menampilkan mana yang terisi). Perintah yang kosong **tidak dijalankan**
   dan hasilnya jatuh ke `reported`; minta user mengisinya atau laporkan terus terang.
3. **Lint & test sendiri dulu** bila perlu melihat detail: pakai perintah dari konvensi proyek
   (`AGENTS.md`, `pyproject.toml`, `package.json`). Lengkapi dengan `qa-quality-gate` (analisis
   statis, keamanan, cakupan). Test gagal = berhenti, perbaiki, ulangi.
4. **Jalankan** `rakit verify` (tambahkan `--e2e` bila ada `e2e_command` dan perubahan terlihat
   user; `--test-file <berkas>` untuk menandai file uji). Perintah dijalankan berurutan dan berhenti
   di kegagalan pertama; batas waktu bawaan 600 detik (`--timeout`).
5. **Baca hasilnya**: `status: ready_for_qa` (kode keluar 0) atau `verification_failed` (1).
   Perhatikan juga:
   - `evidence_source`: `executed` (CLI menjalankan, exit code terukur) atau `reported` (dari
     `--note`/`--log`/`--no-run`, **tidak diverifikasi**). Laporkan apa adanya; jangan menyebut
     `reported` sebagai "lulus terukur". Jangan memakai `--simulate`.
   - `path_fence`: `forbidden_paths` selalu memblokir; berkas di luar `allowed_paths` hanya
     peringatan kecuali `--strict-paths`. Berkas di luar pagar: kembalikan atau eskalasi.
   - `server_verify_status` dan `ticket_status`: `no_token` atau `http_*` berarti hasil belum tercatat di server.
6. **Bukti visual** untuk tiket yang punya layar: tangkapan layar atau rekaman **asli**
   (`--evidence-file` atau `verification.evidence_dir`, diekspor sebagai `RAKIT_EVIDENCE_DIR`).
   Jangan membuat gambar dari teks atau mockup. Tiket tanpa layar cukup dengan log verifikasi. Bila
   `evidence_hint` muncul, lengkapi lalu jalankan ulang. Video hanya dicatat (bukan diunggah)
   kecuali `--upload-video`; pastikan video tidak ter-commit (`tracked_videos`).
7. **Laporan** ke user, lalu `rakit sync --note "..."` agar tercatat di server:

| Pemeriksaan | Hasil |
|---|---|
| To-do | 8/8 |
| Lint | bersih |
| Test | 42 lulus, 0 gagal, coverage 87% (contoh format) |
| rakit verify | ready_for_qa, asal bukti: executed |
| Pagar jalur | bersih |

8. Semua lulus: nyatakan tiket siap QA/UAT dan sarankan `tool-rakit-uat` untuk perubahan yang
   terlihat user. `--auto-close` (mengesahkan G2 dan G3 sampai DONE tanpa peninjau) hanya bila
   user memintanya eksplisit untuk tiket itu. Jangan menyatakan lulus untuk langkah yang tidak dijalankan.

## Checklist

- [ ] To-do `[x]`; `rakit.yaml` terkonfigurasi atau keterbatasannya dilaporkan
- [ ] `rakit verify` dijalankan; asal bukti (`executed`/`reported`) disebut
- [ ] Pagar jalur bersih; bukti visual asli bila ada layar
- [ ] Hasil dikirim ke server (`server_verify_status`) dan dilaporkan jujur

## Keluaran akhir (serah terima)

```yaml
rakit_verify:
  ticket: "<KEY>"
  result: "ready_for_qa|verification_failed|tidak dijalankan"
  evidence_source: "executed|reported"
  path_fence: "bersih|peringatan|diblokir"
  server: "tercatat|no_token|galat"
  evidence_files: <angka>
  open_issues: ["<perbaikan>"]
```
