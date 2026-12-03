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
  version: "1.1.0"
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
  last-reviewed: "2026-12-02"
---

# Quality Gate

Setiap butir dinilai dengan bukti (path file, perintah + output, tautan CI):

| Status | Arti |
|---|---|
| **Lulus** | Ada bukti yang bisa diperiksa ulang |
| **Gagal** | Diperiksa dan tidak memenuhi |
| **Tidak diverifikasi** | Tidak bisa diperiksa di sini (tidak ada tool, lingkungan, atau akses); tulis alasannya dan perintah untuk menjalankannya. **Tidak dihitung lulus** |
| **N/A** | Tidak berlaku, dengan alasan satu kalimat |

Gerbang lulus hanya bila semua butir Lulus atau N/A. Konvensi proyek boleh menambah atau
mengganti butir dan ambang (mis. coverage minimum); skill ini tidak menetapkan angka sendiri.

**Hubungan dengan skill lain.** Butir otomatis (test, lint, typecheck, build) dijalankan
dengan perintah proyek, sesuai prinsip "selesai artinya terbukti" di `dev-ai-assisted-workflow`.
Proyek RAKIT memakai gerbang G1–G3 (`tool-rakit`, verifikasi G2 di `tool-rakit-verify`);
UAT dijalankan dengan `qa-uat-release`.

## 1. Definition of Ready (boleh mulai development)

- [ ] PRD berstatus Approved (atau keputusan eksplisit untuk mulai dari Draft)
- [ ] User story punya acceptance criteria yang bisa diuji (Given/When/Then)
- [ ] Desain arsitektur ada bila fitur menyentuh struktur data atau integrasi baru
- [ ] Wireframe/spesifikasi layar ada untuk layar kompleks
- [ ] Ketergantungan dan pertanyaan terbuka yang memblokir sudah terjawab

## Cara Menemukan Perintah Pemeriksaan

Urutan pencarian: `AGENTS.md`/`CLAUDE.md` → `CONTRIBUTING.md`/README → `Makefile`/`justfile`
→ `pyproject.toml`/`package.json`/`composer.json` → konfigurasi CI (`.github/workflows/`,
`.gitlab-ci.yml`). Perintah yang dipakai CI adalah standar paling kuat. Bila tidak ada
perintah sama sekali, catat sebagai temuan (proyek belum punya gerbang otomatis).

## 2. Definition of Done (boleh ditandai selesai)

- [ ] Setiap acceptance criterion punya bukti: test otomatis yang menyebutnya, atau
      pemeriksaan manual yang tercatat (lihat tabel AC di laporan)
- [ ] Test otomatis untuk logika bisnis lulus; lint/format dan typecheck bersih (perintah
      dijalankan, output dikutip). Status CI pada commit terakhir dipakai sebagai bukti bila ada
- [ ] Dokumentasi modul dibuat/diperbarui (`doc-module`)
- [ ] API berubah → dokumentasi API diperbarui (`doc-api`)
- [ ] Keputusan arsitektur besar → ADR (`arch-adr`)
- [ ] Tidak ada rahasia di kode/commit (pemindai rahasia proyek, mis. gitleaks, atau
      pencarian pola kunci/token); dependensi baru terverifikasi ada di registri resmi dan
      lolos audit kerentanan proyek bila tersedia (mis. `pip-audit`, `npm audit`)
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
| Lint | Tidak diverifikasi | Tidak ada akses shell; jalankan `ruff check .` |

| Acceptance criterion | Bukti | Status |
|---|---|---|
| AC1 | `tests/test_export.py::test_only_approved` | Lulus |
| AC2 | Tidak ada implementasi maupun test untuk 403 | Gagal |

Keputusan: BELUM LULUS. Tindak lanjut: ...
```

Bagian AC hanya untuk DoD. Untuk DoR, tabel butir saja, ditambah usulan acceptance
criteria yang bisa diuji bila yang ada masih kabur.

Jangan menyatakan lulus untuk langkah yang tidak benar-benar dijalankan.
