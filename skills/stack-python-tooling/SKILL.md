---
name: stack-python-tooling
description: >-
  Standar tooling proyek Python: lingkungan virtual per proyek (tidak install ke
  sistem), pyproject.toml sebagai sumber konfigurasi, manajemen dependensi
  dengan berkas kunci (uv, pip-tools, atau Poetry) dan versi dipin, ruff untuk
  lint dan format, pytest, mypy opsional, pre-commit, pemisahan dependensi dev
  dan produksi, audit dependensi (pip-audit), dan kewaspadaan terhadap paket
  asing atau salah ketik (typosquatting) sebelum install. Pakai saat memulai
  proyek Python, merapikan requirements yang tidak dipin, menambah linter atau
  formatter, memperbaiki "di mesin saya jalan", atau menambah dependensi baru.
  Bukan untuk detail Django (stack-django) atau pipeline CI (ops-ci-cd).
metadata:
  version: "1.0.0"
  status: active
  domain: stack
  type: knowledge
  phase: build
  roles: "developer, devops"
  tags: "python, pyproject, venv, ruff, pytest, dependencies, lockfile, pip-audit"
  inputs: "repo Python; requirements atau pyproject yang ada; kebutuhan tim"
  outputs: "pyproject.toml, berkas kunci dependensi, konfigurasi ruff dan pytest, pre-commit, perintah standar (Makefile atau skrip), laporan temuan dependensi"
  requires: ""
  next: "ops-ci-cd, stack-pytest-django, dev-code-review"
  dependencies: "Python 3.10+; pip; uv atau pip-tools (opsional)"
  limitations: "Tidak mencakup packaging untuk publikasi ke PyPI secara rinci. Versi alat di contoh perlu diverifikasi terhadap rilis terbaru. Belum diuji bersama agen sungguhan; tetap draft sampai evals lulus."
  example: "Rapikan tooling proyek Python ini: venv, dependensi terkunci, lint, dan tes"
  last-reviewed: "2026-12-11"
---

# Tooling Python

Tooling yang seragam membuat hasil sama di laptop, CI, dan server. Dependensi baru adalah kode
asing yang berjalan dengan hak aplikasi, jadi penambahannya adalah keputusan, bukan refleks.

## Prinsip

- **Satu lingkungan virtual per proyek.** Tidak `pip install` ke Python sistem dan tidak memakai `sudo pip`.
- **Dependensi dipin dan terkunci.** Berkas kunci di-commit; `requirements` tanpa versi tidak dipakai
  untuk produksi.
- **Periksa sebelum install.** Paket yang namanya mirip yang populer (salah ketik), baru dibuat,
  atau tidak punya repositori jelas ditandai dan ditanyakan ke user sebelum diinstal.
- **Satu sumber konfigurasi.** `pyproject.toml` memuat metadata, ruff, pytest, mypy.
- **Perintah standar terdokumentasi** di AGENTS.md atau README agar manusia dan agen memakai yang sama.

## Langkah

### 1. Inventaris

Versi Python yang dipakai, cara install sekarang, apakah ada `requirements*.txt`, `setup.py`, `Pipfile`,
atau `pyproject.toml`, dan perintah tes yang berjalan. Jangan menghapus berkas lama sampai pengganti diuji.

### 2. Lingkungan dan dependensi

```bash
python -m venv .venv
. .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Pilih satu alat penguncian (uv, pip-tools, Poetry) dan catat alasannya; contoh pip-tools:
`requirements.in` (dependensi langsung) dihasilkan jadi `requirements.txt` terpin dengan hash
(`pip-compile --generate-hashes`). Pisahkan `requirements-dev.in` untuk alat dev.

### 3. Audit paket sebelum install

Untuk tiap paket baru atau yang mencurigakan: apakah ejaan benar (bandingkan dengan nama yang
dimaksud), apakah punya repositori dan riwayat rilis, jumlah pengguna, lisensi. Bila ragu, jangan
install; laporkan dan minta keputusan user. Setelah install: `pip-audit` untuk kerentanan yang diketahui.

### 4. Konfigurasi

```toml
[tool.ruff]
line-length = 100
target-version = "py312"

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP", "S"]

[tool.pytest.ini_options]
addopts = "-q"
testpaths = ["tests"]
```

Sesuaikan `target-version` dan aturan dengan proyek. Aturan `S` (bandit) menangkap pola tidak aman.

### 5. Pre-commit dan perintah standar

`pre-commit` menjalankan ruff dan pemeriksaan berkas besar atau kunci privat. Sediakan satu
tempat perintah (target Makefile atau skrip): `install`, `lint`, `test`, `audit`.

### 6. Verifikasi

Buat lingkungan baru dari nol, install dari berkas kunci, jalankan lint dan tes; catat hasil. Bila
alat atau jaringan tidak tersedia, laporkan sebagai belum diverifikasi.

## Checklist

- [ ] Lingkungan virtual per proyek; tidak install ke sistem
- [ ] Dependensi dipin dan berkas kunci di-commit
- [ ] Paket baru atau mencurigakan diperiksa dan dilaporkan sebelum install
- [ ] `pyproject.toml` memuat konfigurasi ruff dan pytest
- [ ] `pip-audit` dijalankan atau dilaporkan belum
- [ ] Perintah standar terdokumentasi; pemasangan dari nol diuji

## Keluaran akhir (serah terima)

```yaml
tooling_result:
  files_changed: []
  lock_tool: ""
  packages_flagged: []
  commands_verified: []
  commands_not_verified: []
  open_questions: 0
```
