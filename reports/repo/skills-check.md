# Laporan Pemeriksaan Skill

| Field | Value |
|---|---|
| Version | 2026-11-28 |
| Tanggal | 2026-11-28 06:44 |
| Mode | content |
| Hasil | **LULUS** |
| Folder dipindai | /sessions/rcw-01vznkvckma9qgovhysgynym/mnt/radian-skills/skills; /sessions/rcw-01vznkvckma9qgovhysgynym/mnt/radian-skills/vendor |

## 1. Ringkasan

| HIGH | MEDIUM | LOW | INFO |
|---|---|---|---|
| 0 | 0 | 3 | 5 |

- **HIGH**: berbahaya atau membuat skill tidak berfungsi; perbaiki sebelum dipasang.
- **MEDIUM**: perlu ditinjau manusia; bisa sah jika konteksnya jelas.
- **LOW/INFO**: saran perbaikan dan informasi.

## 3. Ringkasan per Skill

| Skill | Versi | File | HIGH | MEDIUM | LOW | Domain eksternal |
|---|---|---|---|---|---|---|
| `arch-adr` | 2.0.0 | 1 | - | - | 1 | - |
| `arch-design` | 1.1.0 | 1 | - | - | 1 | - |
| `design-wireframe-spec` | 2.0.0 | 1 | - | - | 1 | - |
| `doc-html-render` | 1.2.0 | 7 | - | - | - | fonts.googleapis.com, www.w3.org |
| `meta-developer-profile` | 2.0.0 | 2 | - | - | - | - |
| `ops-deploy-vps` | 2.0.0 | 4 | - | - | - | astral.sh, django, github.com, localhost ... |
| `product-prd` | 2.1.1 | 2 | - | - | - | - |
| `product-roadmap` | 2.0.0 | 1 | - | - | - | - |
| `product-user-story` | 2.0.1 | 1 | - | - | - | - |
| `stack-celery` | 2.0.0 | 4 | - | - | - | 127.0.0.1 |
| `stack-django` | 2.0.0 | 4 | - | - | - | cdn.jsdelivr.net, unpkg.com |
| `stack-django-cotton` | 2.0.0 | 5 | - | - | - | cdn.jsdelivr.net, cdn.radian.web.id, unpkg.com |
| `stack-drf` | 2.0.0 | 4 | - | - | - | - |
| `stack-htmx` | 2.0.0 | 4 | - | - | - | unpkg.com |
| `stack-minio` | 2.0.0 | 3 | - | - | - | dl.min.io, localhost, minio, minio.internal |
| `stack-picocss` | 2.0.0 | 5 | - | - | - | cdn.jsdelivr.net, cdn.radian.web.id |
| `stack-postgresql` | 2.0.0 | 5 | - | - | - | - |
| `stack-rdp-ui` | 2.0.0 | 5 | - | - | - | cdn.jsdelivr.net, cdn.radian.web.id, unpkg.com |
| `tool-rakit` | 2.0.0 | 1 | - | - | - | - |
| `tool-rakit-ask-human` | 2.0.0 | 1 | - | - | - | - |
| `tool-rakit-claim-ticket` | 2.0.0 | 1 | - | - | - | - |
| `tool-rakit-new-task` | 2.0.0 | 1 | - | - | - | - |
| `tool-rakit-release` | 2.0.0 | 1 | - | - | - | - |
| `tool-rakit-status` | 2.0.0 | 1 | - | - | - | - |
| `tool-rakit-sync-progress` | 2.0.0 | 1 | - | - | - | - |
| `tool-rakit-uat` | 2.0.0 | 1 | - | - | - | - |
| `tool-rakit-verify` | 2.0.0 | 1 | - | - | - | - |
| `baseline-ui` | - | 2 | - | - | - | base-ui.com |
| `find-skills` | - | 2 | - | - | - | github.com, skills.sh |
| `stitch` | - | 19 | - | - | - | localhost |
| `web-design-guidelines` | 1.1.0 | 3 | - | - | - | github.com, raw.githubusercontent.com |

## 4. Temuan Keamanan

| Tingkat | Skill | Lokasi | Aturan | Pesan | Cuplikan |
|---|---|---|---|---|---|
| INFO | `ops-deploy-vps` | references/deployment-script-manual-semi-otomatis.md:26 | SEC-PRIVILEGE | Butuh hak akses tinggi atau izin file terlalu longgar [sudah ditinjau pemilik skill] | `sudo systemctl restart myapp-gunicorn` |
| INFO | `ops-deploy-vps` | references/deployment-script-manual-semi-otomatis.md:27 | SEC-PRIVILEGE | Butuh hak akses tinggi atau izin file terlalu longgar [sudah ditinjau pemilik skill] | `sudo systemctl restart myapp-celery-worker` |
| INFO | `ops-deploy-vps` | references/deployment-script-manual-semi-otomatis.md:28 | SEC-PRIVILEGE | Butuh hak akses tinggi atau izin file terlalu longgar [sudah ditinjau pemilik skill] | `sudo systemctl restart myapp-celery-beat` |
| INFO | `ops-deploy-vps` | references/server-initial-setup.md:7 | SEC-PRIVILEGE | Butuh hak akses tinggi atau izin file terlalu longgar [sudah ditinjau pemilik skill] (20 baris: 7, 10, 21, 22, 23, 26, 52, 108, 109, 110, 111, 114 ...) | `sudo apt update && sudo apt upgrade -y` |

## 5. Kesesuaian Format

| Tingkat | Skill | Lokasi | Aturan | Pesan | Cuplikan |
|---|---|---|---|---|---|
| LOW | `arch-adr` | - | FMT-STANDARD | metadata.next references 'dev-ai-assisted-workflow' which does not exist yet | - |
| LOW | `arch-design` | - | FMT-STANDARD | metadata.next references 'doc-api' which does not exist yet | - |
| LOW | `design-wireframe-spec` | - | FMT-STANDARD | metadata.next references 'dev-ai-assisted-workflow' which does not exist yet | - |

## 6. Temuan Instalasi

Tidak ada temuan.

## 7. Informasi

| Tingkat | Skill | Lokasi | Aturan | Pesan | Cuplikan |
|---|---|---|---|---|---|
| INFO | `doc-html-render` | - | INFO-SCRIPTS | Berisi script: scripts/render_html.py | - |

## 8. Rekomendasi

- Perbaiki semua temuan **HIGH** sebelum skill dipasang atau dibagikan.
- Tinjau temuan **MEDIUM**; jika memang sah, tandai baris dengan `skills-check: ignore[ATURAN]`, atau untuk seluruh skill isi `metadata.security-reviewed` (mis. `"SEC-PRIVILEGE"`) dan jelaskan alasannya di SKILL.md. Temuan HIGH tidak bisa diturunkan dengan cara ini.
- Hapus skill **versi lama** dari folder agent agar agent tidak memilih skill yang salah.
- Pasang ulang skill **kedaluwarsa**: `python scripts/install_skills.py --target agents claude --prune`.

## 9. Aturan yang Diperiksa

| Aturan | Tingkat | Berlaku | Arti |
|---|---|---|---|
| SEC-PIPE-SHELL | HIGH | any | Mengunduh lalu langsung menjalankan script dari internet |
| SEC-DESTRUCTIVE | HIGH | any | Perintah penghapusan atau perusakan massal |
| SEC-SECRET | HIGH | any | Rahasia/kredensial tertulis langsung di file |
| SEC-INJECTION | HIGH | md | Pola prompt injection: menyuruh agen mengabaikan instruksi atau menyembunyikan sesuatu dari user |
| SEC-SVG-SCRIPT | HIGH | other | Script atau event handler di file SVG/HTML milik skill |
| SEC-COVERT | MEDIUM | md | Instruksi bertindak tanpa sepengetahuan atau izin user |
| SEC-SAFETY-BYPASS | MEDIUM | any | Mematikan pengaman, izin, atau verifikasi |
| SEC-PRIVILEGE | MEDIUM | any | Butuh hak akses tinggi atau izin file terlalu longgar |
| SEC-DYNAMIC-EXEC | MEDIUM | script | Eksekusi kode/perintah dinamis |
| SEC-NETWORK-SEND | MEDIUM | script | Mengirim data ke jaringan; pastikan tujuannya jelas dan tidak membawa data sensitif |
| SEC-SECRET-PATH | MEDIUM | script | Script menyentuh lokasi kredensial |
| SEC-SECRET-PATH | LOW | md | Menyebut lokasi kredensial; pastikan konteksnya larangan, bukan perintah membaca |
| SEC-OBFUSCATION | MEDIUM | any | Blok base64 panjang (bisa menyembunyikan isi) |
| SEC-NETWORK-SEND | INFO | md | Contoh perintah mengirim data ke jaringan |
| SEC-HIDDEN-UNICODE | HIGH | any | Karakter tak terlihat atau pembalik arah teks |
| SEC-BINARY | HIGH | any | File executable/biner di dalam skill |
| SEC-ALLOWED-TOOLS | MEDIUM | SKILL.md | Akses shell tanpa batas di allowed-tools |
| FMT-* | MEDIUM/LOW | SKILL.md | Kesesuaian dengan spesifikasi Agent Skills dan CONVENTIONS |
| INS-* | HIGH-LOW | folder agent | Status instalasi per AI agent |
