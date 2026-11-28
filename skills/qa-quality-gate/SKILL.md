---
name: qa-quality-gate
description: >-
  Gerbang mutu generik: Definition of Ready (boleh mulai development) dan
  Definition of Done (boleh ditandai selesai/rilis), checklist kualitas kode
  dan dokumentasi, serta aturan kapan artefak boleh disederhanakan. Pakai
  sebelum mulai mengerjakan story, sebelum menyatakan fitur selesai atau siap
  rilis, saat user bertanya "sudah boleh mulai?", "sudah selesai?", atau "siap
  rilis?". Hasilnya laporan lulus/gagal per butir dengan bukti. Untuk proyek
  RAKIT pakai gerbang G1–G3 di tool-rakit.
metadata:
  version: "1.0.0"
  status: active
  domain: qa
  type: process
  phase: verify
  roles: "developer, qa-engineer, product-manager, lead-agent"
  tags: "quality-gate, definition-of-ready, definition-of-done, checklist, release-readiness"
  inputs: "PRD, user story, kode, hasil test, dokumentasi"
  outputs: "laporan gerbang (lulus/gagal + bukti + tindak lanjut)"
  requires: ""
  next: "qa-uat-release, ops-release"
  dependencies: "Perintah test/lint proyek"
  limitations: "Tidak menjalankan UAT atau rilis; tidak meluluskan butir tanpa bukti"
  example: "Cek Definition of Done untuk fitur export CSV"
  last-reviewed: "2026-11-28"
---

# Quality Gate

Setiap butir dinilai **Lulus / Gagal / N/A** dengan bukti (path file, hasil perintah,
tautan). Butir tanpa bukti = Gagal. Konvensi proyek boleh menambah atau mengganti butir.

## 1. Definition of Ready (boleh mulai development)

- [ ] PRD berstatus Approved (atau keputusan eksplisit untuk mulai dari Draft)
- [ ] User story punya acceptance criteria yang bisa diuji (Given/When/Then)
- [ ] Desain arsitektur ada bila fitur menyentuh struktur data atau integrasi baru
- [ ] Wireframe/spesifikasi layar ada untuk layar kompleks
- [ ] Ketergantungan dan pertanyaan terbuka yang memblokir sudah terjawab

## 2. Definition of Done (boleh ditandai selesai)

- [ ] Kode memenuhi semua acceptance criteria
- [ ] Test otomatis untuk logika bisnis lulus; lint/format bersih (perintah dijalankan)
- [ ] Dokumentasi modul dibuat/diperbarui (`doc-module`)
- [ ] API berubah → dokumentasi API diperbarui (`doc-api`)
- [ ] Keputusan arsitektur besar → ADR (`arch-adr`)
- [ ] Tidak ada rahasia di kode/commit; dependensi baru diperiksa
- [ ] UAT lulus untuk perubahan yang terlihat user (`qa-uat-release`)
- [ ] CHANGELOG/catatan rilis diperbarui saat akan rilis (`ops-release`)

## 3. Checklist Kualitas (per sprint atau sebelum deploy)

| Area | Butir |
|---|---|
| Kode | Docstring di fungsi publik baru; tidak ada magic number tanpa nama; keputusan teknis diberi komentar; tidak ada kode mati besar |
| Dokumentasi | Dokumen modul dan CHANGELOG sesuai kondisi kode |
| Kesehatan proyek | `AGENTS.md`/README masih benar; TODO lama punya tiket |

## 4. Boleh Disederhanakan

| Situasi | Boleh dilewati |
|---|---|
| Hotfix kecil | PRD dan story formal; cukup deskripsi di commit + catatan rilis |
| CRUD standar | Wireframe formal |
| Keputusan kecil dan mudah dibalik | ADR |
| Eksperimen yang mungkin dibuang | PRD ringkas (latar belakang, tujuan, metrik) |

Langkah yang dilewati **dicatat** beserta alasannya; jangan dilewati diam-diam.

## 5. Laporan

```markdown
## Quality Gate: <DoR|DoD> <fitur>
| Butir | Status | Bukti |
|---|---|---|
| Test lulus | Lulus | `pytest`: 42 passed |
| Dokumentasi modul | Gagal | docs/modules/export.md belum ada |
Keputusan: BELUM LULUS. Tindak lanjut: ...
```

Jangan menyatakan lulus untuk langkah yang tidak benar-benar dijalankan.
