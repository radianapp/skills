# Skill Conventions

Standar membuat, menamai, mengelompokkan, dan memelihara skill di repo ini.
Tujuan: skill **generik**, **mudah dicari**, **aman berubah**, dan siap dipakai
agen (Lead Agent → agen per role → skill + tools).

## 1. Prinsip

1. **Satu sumber kebenaran.** Semua skill hidup di `skills/` repo ini. Salinan di
   claude.ai, `~/.claude/skills`, atau plugin adalah hasil distribusi, bukan tempat edit.
2. **Generik dulu, spesifik belakangan.** Skill tidak menyebut organisasi, orang,
   project, atau path khusus. Hal spesifik masuk ke lapisan di atasnya (lihat §6).
3. **Pisahkan proses dan pengetahuan.** Skill `process` (PRD, ADR, debug) tidak
   menyebut teknologi. Skill `knowledge` (`stack-django`, `stack-htmx`) yang memuat
   detail teknologi. Saat teknologi berganti, cukup ganti skill `stack-*`.
4. **Progressive disclosure.** `description` singkat untuk routing, `SKILL.md`
   < 500 baris untuk alur, detail di `references/` yang dibaca saat perlu.
5. **Jelaskan alasan, bukan hanya aturan.** Model mengikuti "kenapa" lebih baik
   daripada deretan WAJIB/JANGAN.

## 2. Arsitektur

```
                 ┌─────────────────────────────┐
                 │         Lead Agent          │  baca catalog.json + roles/*.yaml
                 └──────┬───────────┬──────────┘
          ┌─────────────┘           └─────────────┐
   ┌──────▼───────┐  ┌──────────────┐   ┌─────────▼────┐
   │ PM agent     │  │ Architect    │   │ Developer    │  roles/<role>.yaml
   │ skills+tools │  │ skills+tools │   │ skills+tools │
   └──────┬───────┘  └──────┬───────┘   └──────┬───────┘
          ▼                 ▼                  ▼
   product-prd ──next──▶ arch-adr ──next──▶ dev-* / stack-*      skills/<name>/SKILL.md
```

- **Skill** tidak tahu siapa yang memakainya (loose coupling).
- **Role** memilih skill (eksplisit lewat `required/optional`, atau dinamis lewat `select`).
- **Lead Agent** routing pakai `catalog.json` (ringan), lalu memuat `SKILL.md`
  hanya untuk skill yang dipilih.
- Skill saling terhubung lewat `metadata.next` / `metadata.requires` (nama, bukan nomor).

## 3. Struktur Repo

```
skills/
  product-prd/
    SKILL.md              # wajib
    references/           # detail yang dibaca saat perlu
    assets/               # template/file output (opsional)
    scripts/              # kode deterministik (opsional)
    evals/<case>/         # test case (format `claude plugin eval`)
roles/<role>.yaml
docs/                     # DOMAINS.md, INSTALL.md, SKILL-AUDIT.md (+ HTML)
vendor/                   # skill eksternal, apa adanya
taxonomy.yaml
scripts/skills_catalog.py
catalog.json              # generated, dibaca agen dan orkestrator
index.md / index.html     # generated, katalog untuk manusia
packages/<id>.yaml        # paket kerja (lihat docs/PACKAGES.md)
schemas/                  # JSON Schema role, paket, catalog
archive/                  # skill yang sudah dipensiunkan
```

Folder `skills/` sengaja **flat**: nama folder = `name` skill (syarat spec), dan
prefix domain sudah mengelompokkan saat diurutkan. Kategori tambahan lewat metadata.

## 4. Penamaan

Format: **`<domain>-<subjek>[-<kualifier>]`**, kebab-case.

| Aturan | Alasan |
|---|---|
| Huruf kecil, angka, `-`; maks 64 karakter; sama dengan nama folder | Syarat Agent Skills spec |
| Diawali domain dari `taxonomy.yaml` | Daftar skill di UI itu flat; prefix = pengelompokan gratis, dan mudah di-filter (lihat `docs/DOMAINS.md` untuk cakupan tiap domain) |
| Subjek = kata benda/objek kerja (`prd`, `adr`, `debugging`) | Konsisten dan mudah ditebak |
| Bahasa Inggris untuk nama (isi skill Bahasa Indonesia, lihat §4a) | Universal untuk agen, tool, dan kolaborator |
| Tanpa nama organisasi, orang, project, atau nomor urut (`01-`, `skill-05`) | Nama harus tetap benar walau konteks berubah |
| Tanpa kata kabur: `helper`, `utils`, `misc`, `baru`, `new`, `v2` | Versi ada di metadata, bukan di nama |
| Tidak mengandung `claude` / `anthropic` | Dilarang platform |

Contoh: `product-prd`, `product-user-story`, `arch-adr`, `dev-debugging`,
`qa-quality-gate`, `stack-django`, `tool-context7`, `meta-skill-authoring`.

## 3a. CLI dan Otomatisasi

Semua operasi lewat `skill` (`skill.ps1`, `skill.cmd`, `skill.sh` → `scripts/skill_cli.py`).
Perintah yang mengubah file atau folder AI agent menampilkan rencana dan meminta konfirmasi;
`--dry-run` untuk mencoba, `--yes` untuk otomatisasi. Edit skill bisa manual
(`skill edit`) atau lewat AI (`skill ai <nama> "instruksi"`); keduanya diikuti validasi
otomatis. AI yang bekerja di repo ini mengikuti `AGENTS.md`. Validasi juga berjalan di git
hook `pre-commit` (`skill hooks install`) dan GitHub Actions (`.github/workflows/skills-ci.yml`).

## 4a. Bahasa dan Format Output

| Bagian | Bahasa / format | Alasan |
|---|---|---|
| Nama skill, key metadata | Inggris | Stabil untuk tool dan agen |
| Isi `SKILL.md`, `references/`, `description` | Bahasa Indonesia, istilah teknis tetap Inggris (PRD, acceptance criteria, MoSCoW) | Bahasa kerja tim |
| Heading template dokumen output | Inggris, tetap | Agen dan script selalu menemukan section yang sama |
| Isi dokumen output | Mengikuti bahasa user atau project | Dokumen untuk pembacanya |
| File dokumen output | Markdown sebagai sumber + HTML hasil render skill `doc-html-render` | MD mudah di-diff dan dibaca agen; HTML nyaman dibaca, dibagikan, dicetak |

Setiap skill yang menghasilkan dokumen menutup alurnya dengan merender HTML lewat
`doc-html-render` (sidebar daftar isi, hamburger di dekat logo, tema terang/gelap,
ukuran huruf, layar penuh, cetak). Jangan mengedit HTML secara manual: ubah `.md`, render ulang.

Gaya visual (mis. Dasa UI v2), logo, dan font ditetapkan **per project** lewat
`.doc-html-render.yaml`, bukan di dalam skill. Ilustrasi konsep memakai SVG animasi
dan diagram teknis memakai Mermaid (aturan di `doc-html-render/references/svg-illustration.md`).

## 5. Frontmatter Standar

```yaml
---
name: product-prd
description: >-
  <Apa yang dilakukan> + <kapan dipakai, dengan frasa yang biasa diucapkan user>
  + <kapan TIDAK dipakai>. Maks 1024 karakter, tanpa tanda < >.
metadata:
  version: "2.0.0"            # semver
  status: active              # draft | active | deprecated | archived
  domain: product             # = prefix nama
  type: process               # process | knowledge | tool | meta
  phase: define               # discover|define|design|build|verify|release|operate|any
  roles: "product-manager, product-owner"   # petunjuk, bukan pengikat
  tags: "prd, requirements, scope"          # bebas, huruf kecil
  inputs: "..."               # kontrak masukan (untuk agen)
  outputs: "..."              # kontrak keluaran (untuk agen)
  requires: ""                # skill yang harus ada sebelumnya
  next: "product-user-story, arch-adr"     # skill lanjutan yang lazim
  replaced-by: ""             # wajib diisi jika status deprecated
  security-reviewed: ""       # opsional: aturan skills_check yang sudah ditinjau (mis. "SEC-PRIVILEGE")
  dependencies: ""            # apa yang harus ada: tool, library, skill lain, file
  limitations: ""             # apa yang tidak dilakukan skill ini
  example: ""                 # contoh permintaan user yang memicu skill
  last-reviewed: "2026-11-28"
---
```

Kenapa semua di bawah `metadata`: spec hanya mengenal `name`, `description`,
`license`, `compatibility`, `metadata`, `allowed-tools`. Key lain di level atas
(seperti `version:`, `trigger:`) bisa diabaikan atau ditolak runtime. Nilai
`metadata` ditulis sebagai string (daftar dipisah koma) agar sesuai spec.

Field khusus runtime (mis. `disable-model-invocation: true` di Claude Code untuk
skill yang hanya boleh dipanggil manual) boleh ditambahkan, validator memberi warning.

## 6. Lapisan Konfigurasi (agar skill tetap generik)

Urutan prioritas, paling kuat di atas:

1. **Permintaan user saat ini**
2. **Konvensi project**: `AGENTS.md` / `CLAUDE.md` / `docs/` di repo project
   (lokasi PRD, bahasa dokumen, approver, stack)
3. **Overlay organisasi** (opsional): skill `org-<nama>` atau `references/org.md`
   di repo terpisah, berisi standar perusahaan
4. **Default skill** (repo ini)

Skill selalu berkata "ikuti konvensi project jika ada; jika tidak, default-nya X".
Dengan begitu satu skill bisa dipakai di banyak project dan organisasi.

## 7. Menghadapi Perubahan

| Perubahan | Di mana diubah | Versi |
|---|---|---|
| Perbaikan kata / contoh | SKILL.md / references | patch `2.0.1` |
| Langkah atau section baru, kompatibel | SKILL.md | minor `2.1.0` |
| Output/kontrak berubah (template, handoff, path) | SKILL.md + evals | major `3.0.0` |
| Teknologi berganti | skill `stack-*` saja; process tidak disentuh | sesuai skill stack |
| Skill diganti | lama: `status: deprecated`, `replaced-by: <baru>` | lama dibekukan |

- **Evals = regression test.** Setiap perubahan minor/major jalankan `evals/` dan
  bandingkan dengan versi sebelumnya.
- **Review berkala.** `last-reviewed` lebih tua dari `review_days` → warning di validator.
- **Commit message**: `feat(product-prd): ...`, `fix(stack-django): ...` agar
  riwayat per skill mudah dilacak (`git log -- skills/product-prd`).
- **Lifecycle**: `draft` (eksperimen) → `active` → `deprecated` (masih jalan,
  arahkan ke pengganti) → `archived` (tidak didistribusikan).

**Menghapus skill** (contoh `stack-rdp-ui`), selalu bertahap agar tidak ada yang rusak:

| Langkah | Perintah / tindakan |
|---|---|
| 1. Lihat dampak dan tandai deprecated | `python scripts/skills_catalog.py retire stack-rdp-ui --replaced-by <pengganti>` (atau `--no-replacement`) |
| 2. Perbarui skill, role, dan paket yang merujuk | Daftar rujukan dicetak oleh perintah di atas |
| 3. Masa transisi | Skill tetap terpasang dengan label `[DEPRECATED]` di description |
| 4. Arsipkan | `python scripts/skills_catalog.py retire stack-rdp-ui --no-replacement --archive` → pindah ke `archive/` |
| 5. Bersihkan dari AI agent | `python scripts/install_skills.py --target agents claude --prune` |
| 6. Catat | Commit + baris di CHANGELOG |

## 8. Hubungan Antar Skill

- Rujuk dengan **nama**: "lanjutkan dengan skill `arch-adr`". Jangan "lihat skill 05".
- Setiap skill harus tetap berguna walau skill rujukannya tidak terpasang.
- Gunakan **handoff block** (YAML kecil di akhir output) supaya agen berikutnya
  bisa mengambil hasil tanpa membaca ulang seluruh dokumen.
- `python scripts/skills_catalog.py validate` memeriksa rujukan `next`/`requires`
  yang belum ada, dan `roles` menampilkan skill yang dibutuhkan role tetapi belum dibuat.

## 9. Distribusi

| Target | Cara |
|---|---|
| Claude Code (lokal) | symlink/copy `skills/*` ke `~/.claude/skills/` atau `.claude/skills/` project |
| claude.ai / Cowork | upload per skill (atau lewat Skill Creator); repo tetap sumbernya |
| Tim / multi-mesin | jadikan repo ini plugin marketplace (`.claude-plugin/`), satu plugin per domain bila perlu |
| Lead Agent custom | baca `catalog.json` + `roles/*.yaml`, muat `SKILL.md` on-demand |

Catatan: upload lewat kartu di claude.ai hanya menyimpan `name`, `description`,
dan isi SKILL.md. Karena itu isi inti (alur + template) ditaruh di SKILL.md;
`references/` hanya pengayaan.

## 9a. Repo Inti dan Repo Overlay

Satu repo inti (repo ini) berisi skill generik. Organisasi atau project yang butuh
konvensi sendiri membuat **repo overlay** dengan `skill init <folder> --name <repo>`.

| Hal | Repo inti | Repo overlay |
|---|---|---|
| Isi | Skill generik, vendor, tooling, taxonomy | Skill `org-*` (dan role/paket) khas organisasi |
| `skill.config.yaml` | `repo_id` | `repo_id`, `upstream_path` atau `upstream_url`, `install_upstream` |
| Validasi | Nama unik di repo ini | Nama tidak boleh sama dengan skill upstream; rujukan `next`/`requires` boleh ke skill upstream |
| Katalog | Skill sendiri | Skill sendiri + bagian "Skill dari Upstream" |
| Instalasi | Skill sendiri | Skill sendiri, lalu installer upstream (bila `install_upstream: true`) |
| Tooling | Sumber | Salinan; perbarui dengan `skill tooling update` |

Aturan:

- Domain `org` hanya dipakai di repo overlay. Skill yang ternyata berguna untuk semua
  project dipindahkan ke repo inti (diusulkan, ditinjau, lalu skill overlay dipensiunkan
  dengan `--replaced-by`).
- Penanda `.installed-by-skills-repo` di setiap salinan terpasang berisi `repo=`.
  Instalasi tidak menimpa folder milik repo lain dan `--prune` hanya menghapus salinan
  repo itu sendiri.
- Upstream lokal (`upstream_path`) tidak diubah otomatis; upstream dari URL diambil ke
  `.upstream/` (diabaikan git) dengan `skill upstream sync`.
- AI di project mana pun menemukan repo lewat `SKILLS_HOME` (`skill home --apply`) dan
  skill `meta-skill-library`.

## 10. Checklist Skill Baru / Perubahan

- [ ] Nama sesuai §4, folder = `name`
- [ ] `description` memuat apa, kapan, kapan tidak (frasa nyata user, termasuk Bahasa Indonesia bila relevan)
- [ ] Metadata lengkap, nilai sesuai `taxonomy.yaml`
- [ ] Tidak ada nama organisasi/orang/project/path khusus (cek `forbidden_terms`)
- [ ] Process skill tidak menyebut teknologi tertentu
- [ ] Mendukung mode interaktif dan non-interaktif (dipanggil agen)
- [ ] Isi skill dalam Bahasa Indonesia; dokumen output dirender HTML via `doc-html-render`
- [ ] Ada kontrak `inputs` / `outputs` dan handoff bila menghasilkan artefak
- [ ] Minimal 2–3 test case di `evals/`
- [ ] Metadata `dependencies`, `limitations`, dan `example` terisi (tampil di index.html)
- [ ] `python scripts/skills_catalog.py build` lulus tanpa error dan index.html ikut diperbarui
- [ ] `python scripts/skills_check.py content` tanpa temuan HIGH; temuan MEDIUM sudah ditinjau
- [ ] Versi dinaikkan + `last-reviewed` diperbarui

## 11. Risiko & Mitigasi

| Risiko | Mitigasi |
|---|---|
| Salinan skill di banyak tempat tidak sinkron | Edit hanya di repo; distribusi satu arah; versi di metadata |
| Tag liar dan tidak konsisten | Facet terkontrol di `taxonomy.yaml`, divalidasi script |
| Skill tumpang tindih / saling rebut trigger | Bagian "kapan TIDAK dipakai" di description; cek `search` sebelum membuat skill baru |
| Description tidak memicu skill | Uji trigger dengan evals / description optimizer di Skill Creator |
| Skill usang diam-diam | `last-reviewed` + `review_days`, status `deprecated` + `replaced-by` |
| Agen menelan semua skill (boros token) | Role memuat subset; Lead Agent routing via catalog dulu |

## Lampiran A: Migrasi dan Verifikasi Skill Lama

Status migrasi seluruh skill lama (57 folder), prosedur verifikasi, dan usulan skill
baru ada di satu tempat: [docs/SKILL-AUDIT.md](docs/SKILL-AUDIT.md).

## Lampiran B: Skill Eksternal (Vendor)

Skill dari pihak luar disimpan apa adanya di `vendor/<nama>/` beserta `VENDOR.yaml`
(sumber, ref/commit, lisensi, tanggal impor, hash). Tidak diedit dan tidak di-rename,
supaya mudah diperbarui dari sumbernya.

| Situasi | Pilihan |
|---|---|
| Dipakai apa adanya, dirawat aktif oleh pembuatnya | **Vendor**: `python scripts/skills_vendor.py add <path-atau-url-git>` |
| Butuh sedikit penyesuaian organisasi | Vendor + skill overlay sendiri yang merujuknya |
| Butuh perubahan besar, atau sumbernya tidak dirawat | **Konversi** menjadi skill sendiri di `skills/` (cantumkan sumber asli dan lisensinya) |
| Lisensi tidak jelas atau ada temuan HIGH | Jangan dipakai |

**Mencari skill yang sudah ada sebelum membuat dari nol** (`skill find <kata>`):

| Urutan | Sumber | Catatan |
|---|---|---|
| 1 | Repo resmi pembuat tool: `anthropics/skills`, `openai/skills`, `vercel-labs/agent-skills`, `remotion-dev/skills`, `google-labs-code/stitch-skills` | Dirawat pembuat teknologinya; prioritas utama |
| 2 | Registri dengan sinyal kualitas: skills.sh (jumlah instal), tessl.io (skor evals & pemindaian keamanan) | Lihat lisensi, tanggal update, jumlah pemakai |
| 3 | Koleksi komunitas (awesome-agent-skills, dll.) | Kualitas bervariasi; selalu periksa isinya |
| 4 | Tulis sendiri | Untuk proses khas tim/organisasi atau saat tidak ada yang memadai |

Kriteria lolos: lisensi jelas, dirawat (update ≤ 6 bulan), lulus `skill vendor add --dry-run`
(tanpa HIGH), description jelas, dan bila mungkin punya evals. Pola yang sering paling
efektif: **vendor skill teknis resmi** (mis. Remotion) + **tulis skill proses sendiri** yang
merujuknya (mis. naskah dan alur produksi sesuai gaya tim).

`skills_vendor.py` memindai keamanan saat impor, `verify` mendeteksi perubahan lokal,
dan `update` mengambil ulang dari sumber. Pasang skill vendor dengan
`install_skills.py --include-vendor`.

## Lampiran C: Instalasi ke AI Agent

Panduan memasang skill ke Claude, Codex, Gemini CLI, Antigravity, OpenCode, Copilot,
dan Cursor: [docs/INSTALL.md](docs/INSTALL.md) (script: `scripts/install_skills.py`).
