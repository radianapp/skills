# Workflow Pengelolaan Skill

| Field | Value |
|---|---|
| Version | 1.0 |
| Date | 2026-12-02 |
| Berlaku untuk | repo `radian-skills`, CLI `skill` 0.15.0, Skill Manager (`skill ui`) |
| Sumber kebenaran | Dokumen ini (`docs/WORKFLOW.md`); halaman **Panduan** di Skill Manager membacanya langsung |

## 1. Ringkasan

Semua skill diedit di repo (`skills/<nama>/`), tidak pernah di folder AI agent. Folder agent
(`~/.agents/skills`, `~/.claude/skills`, dan lainnya) hanya salinan yang ditulis oleh
`skill sync` atau `skill install`. Perubahan langsung di sana akan tertimpa saat sync berikutnya.

Setiap perubahan skill berjalan lewat urutan yang sama: **buat atau edit → validasi →
eval → ringkasan → sync → rapikan → commit**. Sebuah skill dianggap *terverifikasi* hanya
bila kelima syarat di bagian 6 terpenuhi.

## 2. Peta alur

```text
 (sekali)                                 (berulang, per skill)                                 (berkala)
┌─────────────┐   ┌─────────────┐   ┌─────────────┐   ┌─────────────┐   ┌─────────────┐   ┌─────────────┐
│ 0. Persiapan│──▶│   A. Buat   │──▶│ C. Validasi │──▶│   D. Eval   │──▶│   E. Sync   │──▶│  F. Rapikan │
│  lingkungan │   │   B. Edit   │   │  & cek isi  │   │  & laporan  │   │   ke agent  │   │ folder agent│
└─────────────┘   └─────────────┘   └─────────────┘   └─────────────┘   └─────────────┘   └─────────────┘
                         ▲                 │                 │
                         └─────────────────┴─────────────────┘
                                 gagal → kembali edit
                                                                                                 │
                                                                                                 ▼
                                                                                        commit + rilis (I)

  Sesuai kebutuhan: G. Vendor (skill pihak ketiga) · H. Pensiun & pulihkan. Keduanya lanjut ke C → D → E.
```

| Alur | Kapan | Perintah inti | Halaman UI |
|---|---|---|---|
| 0. Persiapan | Sekali per mesin | `skill doctor`, `skill home --apply`, `skill hooks install` | Dashboard (footer: AI CLI, model) |
| A. Buat skill | Butuh kemampuan baru | `skill new <nama> [--ai "..."]` | Library → Skill baru |
| B. Edit skill | Memperbaiki atau memperbarui | `skill edit <nama>`, `skill ai <nama> "..."` | Detail skill → Edit / Edit lewat AI |
| C. Validasi | Setiap selesai mengedit | `skill build`, `skill check content` | Verifikasi |
| D. Eval | Setiap perubahan minor/major | `skill eval <nama>` | Detail skill → Test (Eval cepat / lengkap) |
| E. Sync | Setelah lulus eval | `skill sync` | Dashboard → Sync ke AI agent |
| F. Rapikan | Setelah sync, atau bila `check install` ada MEDIUM | `skill check install`, `skill tidy` | AI Agent, Arsip |
| G. Vendor | Memakai skill pihak ketiga | `skill find`, `skill vendor add` | Install & Backup |
| H. Pensiun | Skill diganti atau tidak dipakai | `skill retire`, `skill restore` | Detail skill → Arsip; halaman Arsip |
| I. Rilis | Sekumpulan perubahan siap | `VERSION`, `CHANGELOG.md`, git tag | Verifikasi → Preflight |

## 3. Alur 0 — Persiapan lingkungan (sekali per mesin)

| Langkah | Perintah / tindakan | Hasil yang diharapkan |
|---|---|---|
| 1. Cek lingkungan | `skill doctor` | Python, git, AI CLI terdeteksi |
| 2. Pasang Git for Windows | Unduh dari git-scm.com | `bash -c "uname -o"` mencetak `Msys` |
| 3. Dahulukan Git Bash di PATH | Pindahkan `C:\Program Files\Git\bin` di atas `C:\Windows\System32` (PATH user) | Eval dengan `place-files.sh` tidak lagi `scaffold failed` |
| 4. Login Claude Code | Jalankan `claude` sekali | `skill eval` bisa berjalan |
| 5. Patok model (opsional) | `ai_model` dan `ai_judge_model` di `skill.config.yaml` | Hasil eval bisa dibandingkan antar mesin |
| 6. Tentukan target agent | `targets: [agents, claude]` di `skill.config.yaml`; tambah `antigravity`, `antigravity-cli`, dll. bila dipakai | Kolom **Belum** di `skill check install` = 0 untuk agent yang dipakai |
| 7. Akses dari project lain | `skill home --apply` | AI di project lain mengedit repo ini lewat `$SKILLS_HOME`, bukan salinan |
| 8. Git hook | `skill hooks install` | Validasi otomatis sebelum commit |

Sementara di satu sesi PowerShell saja: `$env:Path = "C:\Program Files\Git\bin;" + $env:Path`.

## 4. Alur A — Membuat skill baru

1. **Cek dulu apakah sudah ada.** `skill search <kata>` (lokal) dan `skill find <kata>` (lokal +
   ekosistem). Bila ada skill pihak ketiga yang cocok, pakai alur G.
2. **Tentukan nama** `<domain>-<subjek>` dalam kebab-case, domain dari `taxonomy.yaml`
   (`product`, `arch`, `design`, `dev`, `doc`, `qa`, `sec`, `ops`, `stack`, `tool`, `meta`).
3. **Buat kerangka.** `skill new <nama>` (template) atau `skill new <nama> --ai "deskripsi"`.
   Bila memakai Claude, ikuti skill **skill-creator**: description yang memicu dengan tepat,
   progressive disclosure (detail ke `references/`), dan evals.
4. **Isi frontmatter** sesuai CONVENTIONS: `name`, `description`, dan `metadata` (semua string):
   `version: "1.0.0"`, `status: draft`, `domain`, `type`, `phase`, `roles`, `tags`, `inputs`,
   `outputs`, `requires`, `next`, `dependencies`, `limitations`, `example`, `last-reviewed`.
5. **Buat 2–3 test case** di `evals/<case>/`: `prompt.md`, `case.yaml` (`schema_version: "1.1"`),
   `graders/NN-*.md` (`type: llm`, `focus: trace`, `weight: 1`), dan `place-files.sh` + `files/`
   bila case butuh file awal. Minta bantuan: `skill ai <nama> "buat 2-3 test case evals"`.
6. Lanjut ke alur C dan D. Setelah lulus, ubah `status: draft` → `active`.

## 5. Alur B — Mengedit atau memperbaiki skill

Ini alur yang dipakai untuk backlog perbaikan (S-01, S-02, ...).

1. **Baca** SKILL.md, `references/`, `evals/`, dan `evals/last-run.md` (hasil eval terakhir).
2. **Tandai klaim** yang bisa usang atau salah; cek ke dokumentasi resmi atau uji langsung.
3. **Edit** lewat salah satu: `skill edit <nama>` (editor, validasi otomatis), `skill ai <nama> "instruksi"`,
   Skill Manager (Detail → Edit; dikembalikan otomatis bila validasi gagal), atau minta Claude
   mengedit file di repo.
4. **Naikkan versi** sesuai CONVENTIONS §7 dan isi `last-reviewed` dengan tanggal hari ini:

| Perubahan | Versi | Contoh |
|---|---|---|
| Perbaikan kata atau contoh | patch | 2.1.1 → 2.1.2 |
| Langkah, aturan, atau section baru yang kompatibel | minor | 2.1.1 → 2.2.0 |
| Kontrak berubah: template, handoff, path keluaran | major (evals ikut diperbarui) | 2.2.0 → 3.0.0 |

5. **Perbarui eval** bila perilaku yang diharapkan berubah (grader baru atau kriteria disesuaikan).
6. Lanjut ke alur C, D, E, lalu tulis CHANGELOG (alur I).

## 6. Definisi "terverifikasi"

| # | Syarat | Cara membuktikan |
|---|---|---|
| 1 | Struktur valid | `skill build` 0 error; `skill check content` tanpa HIGH/MEDIUM |
| 2 | Klaim teknis benar | Dicek ke sumber resmi atau diuji; sumber dicatat di CHANGELOG |
| 3 | Perilaku teruji | `skill eval <nama>`: semua case **LULUS**, tidak ada **TIDAK TERUJI** |
| 4 | Rujukan benar | `requires`, `next`, `dependencies` menunjuk skill yang ada di repo |
| 5 | Terpasang sama dengan repo | `skill sync` lalu `skill check install`: Kedaluwarsa = 0 |

## 7. Alur C — Validasi dan cek isi

| Perintah | Memeriksa | Bila gagal |
|---|---|---|
| `skill build` | Frontmatter, standar repo, paket/role; menulis `catalog.json`, `index.md`, `index.html` | Perbaiki error yang disebut, ulangi |
| `skill check content` | Keamanan (perintah berbahaya, rahasia, obfuscation) dan format Agent Skills | HIGH wajib diperbaiki; MEDIUM ditinjau, bila sah tandai `skills-check: ignore[ATURAN]` |
| `skill check preflight` | Semua pemeriksaan sebelum instal (lihat alur E) | Lihat tabel di alur E |

Warning `references '<nama>' which does not exist yet` berarti rujukan ke skill yang belum ada di repo:
buat skill itu atau ganti rujukannya.

## 8. Alur D — Eval dan laporan

```powershell
.\skill eval <nama>          # mode cepat: 1 run per case, tanpa pembanding
.\skill eval <nama> --full   # 3 run per case + pembanding tanpa skill (lebih lama dan mahal)
```

Yang terjadi: tiap case dijalankan di sesi Claude baru dengan skill terpasang, `place-files.sh`
menyiapkan file awal (`--scaffold`), lalu model juri menilai dengan setiap file di `graders/`
(3 suara per grader). Hasil disimpan di:

| File | Isi |
|---|---|
| `evals/last-run.md` | Laporan yang mudah dibaca: apa yang dijalankan, hasil per case dan grader, diagnosis error, langkah berikutnya |
| `evals/last-run.json` | Ringkasan untuk mesin (dibaca Skill Manager dan katalog), riwayat di `previous` |
| `evals/results/last-run-result.json` | Hasil mentah lengkap, termasuk trace |
| `evals/results/<waktu>/report.html` | Laporan visual |

Di Skill Manager: **Library → pilih skill → tab Test**. Kartu *Laporan eval terakhir* menampilkan isi
`last-run.md`, tombol **Buka report.html** membuka laporan visual run terbaru, dan tautan *Run sebelumnya*
membuka run lama (10 terakhir).

Bahasa `last-run.md` diatur `eval_report_lang` (`id` default, atau `en`) di `skill.config.yaml`. Untuk mengganti
bahasa satu laporan tanpa menjalankan eval lagi: `skill eval <nama> --report-only --lang en`, atau tombol **ID/EN** di
kartu laporan. `report.html` dibuat oleh Claude Code dan selalu berbahasa Inggris.

| Status | Arti | Tindakan |
|---|---|---|
| `lulus` | Semua case lulus | Lanjut ke sync |
| `belum lengkap` | Case yang berjalan lulus, tetapi ada case **TIDAK TERUJI** | Perbaiki lingkungan, ulangi |
| `di bawah ambang` | Ada grader yang gagal | Baca grader GAGAL di `last-run.md`, perbaiki skill, ulangi |

| Error lingkungan | Penyebab | Perbaikan |
|---|---|---|
| `scaffold failed ... C:Users...: No such file` | bash WSL dipakai, bukan Git Bash | Langkah 2–3 alur 0 |
| `sandbox required but unavailable` | Tool Bash diberikan tanpa sandbox | Kosongkan Bash dari `eval_allow_tools` |
| `not a trusted plugin directory` / login | Claude Code belum login atau belum dipercaya | Jalankan `claude` sekali |

## 9. Alur E — Sync ke AI agent

`skill sync` menjalankan empat langkah berurutan dan berhenti di langkah pertama yang gagal:

1. **Build katalog** (`skills_catalog.py build`)
2. **Cek keamanan & format** (`skills_check.py content --quiet`)
3. **Preflight** (`skills_check.py preflight`)
4. **Instalasi** ke setiap folder di `targets`, dengan `--prune` (skill repo yang sudah tidak ada dihapus dari folder agent)

| Baris preflight | FAIL / WARN berarti | Perbaikan |
|---|---|---|
| Validasi standar & paket | Ada error validasi | `skill build`, perbaiki |
| Keamanan & format isi | HIGH (FAIL) atau MEDIUM (WARN) | `skill check content` |
| Integritas / lisensi vendor | File vendor diubah lokal | `skill vendor verify`, kembalikan atau `vendor update` |
| Evals sudah dijalankan | Skill ber-eval belum punya hasil | `skill eval <nama>` |
| Versi & CHANGELOG | `CHANGELOG.md` tidak punya judul `## [x.y.z]` untuk isi `VERSION` | Tambah entri berformat `## [0.15.0] - YYYY-MM-DD` |
| Git bersih & ber-tag | Ada perubahan belum di-commit / tag belum ada | Commit; tag saat rilis |
| Skill lama di folder agent | Skill versi lama masih aktif | `skill tidy` (alur F) |

Hanya FAIL yang menghentikan sync (**NO-GO**); WARN berarti **GO dengan catatan**.
Memasang ke agent di luar `targets` sekali saja: `skill install --target antigravity antigravity-cli`.
Mulai ulang AI agent setelah sync agar skill terbaca ulang.

## 10. Alur F — Memeriksa dan merapikan folder agent

`skill check install` menampilkan tabel per agent:

| Kolom | Arti | Tindakan |
|---|---|---|
| OK | Terpasang dan sama persis dengan repo | - |
| Kedaluwarsa | Versi atau isi beda dengan repo | `skill sync` atau `skill tidy` |
| Belum | Skill repo belum ada di folder yang dibaca agent | Tambah agent ke `targets`, lalu `skill install` |
| Versi lama | Skill lama yang sudah digantikan (daftar di `docs/SKILL-AUDIT.md`) | `skill tidy` |
| Duplikat | Nama sama di lebih dari satu folder yang dibaca agent | Identik: aman. Berbeda: `skill tidy --only duplicate` |
| Bukan repo | Skill pribadi atau bawaan aplikasi, bukan dari repo ini | Dibiarkan, tidak dikelola `skill` |

Temuan **LOW** adalah informasi, bukan masalah: salinan identik di `~/.claude` dan `~/.agents`
(wajar, karena tiap agent membaca folder berbeda), duplikat milik aplikasi lain (mis. skill bawaan
Antigravity), dan skill yang belum terpasang di agent yang bukan target. Rinciannya: `skill check install -v`.

`skill tidy` merapikan folder agent dan menanyakan setiap skill (Enter = default). Tidak ada yang dihapus:
semua dipindah ke `~/.skills-archive/<batch>/` beserta `manifest.json`.

| Kategori | Default | Alasan yang ditampilkan |
|---|---|---|
| Versi lama | arsipkan | Pengganti dan catatan dari audit; apakah pengganti sudah terpasang di folder yang sama |
| Kedaluwarsa | perbarui (salinan lama diarsipkan, versi repo dipasang) | Versi terpasang dibanding versi repo |
| Duplikat | arsipkan, atau biarkan bila ada agent yang hanya membaca folder itu | Lokasi versi repo dan agent pembaca |
| Link rusak | arsipkan | Target symlink |
| Skill lain | biarkan | Bukan dari repo ini |

```powershell
.\skill tidy --dry-run [-v]          # rencana + alasan
.\skill tidy [--only legacy duplicate]
.\skill tidy list                    # daftar batch arsip
.\skill tidy restore <batch> [--name X]
```

Perhatikan alasan `PERHATIAN: pengganti belum terpasang di folder ini`: jalankan `skill install`
dulu atau jawab **biarkan**, agar agent tidak kehilangan skill untuk tugas itu.

## 11. Alur G — Skill pihak ketiga (vendor)

1. `skill find <kata>` untuk mencari di katalog lokal dan ekosistem (skills.sh).
2. `skill vendor add <path|url-git> --dry-run` untuk melihat hasil pemindaian, lisensi, dan sha256.
3. `skill vendor add <path|url-git>` untuk mengimpor ke `vendor/<nama>/` (apa adanya + `VENDOR.yaml`).
4. `skill vendor verify` untuk memastikan tidak diubah lokal; `skill vendor update` untuk versi baru.

Skill vendor tidak diedit di repo ini. Untuk menyesuaikan, salin menjadi skill sendiri (alur A).

## 12. Alur H — Pensiun dan pemulihan skill

| Langkah | Perintah |
|---|---|
| 1. Lihat dampak, tandai deprecated | `skill retire <nama> --replaced-by <baru>` (atau `--no-replacement`) |
| 2. Perbarui rujukan skill, role, paket | Daftar dicetak oleh perintah di atas |
| 3. Masa transisi | Skill tetap terpasang dengan label `[DEPRECATED]` |
| 4. Arsipkan | `skill retire <nama> --no-replacement --archive` → `archive/<nama>/` |
| Pulihkan | `skill restore <nama>` |
| Salinan lama di folder agent | `skill tidy` (alur F) |

## 13. Alur I — Rilis repo

0. Sebelum commit: `skill version status` menandai skill yang berubah tapi versinya belum naik; naikkan dengan
   `skill version bump --changed [patch|minor|major] --note "..."` (atau `skill version bump <nama> minor`).
1. Tentukan versi repo (SemVer): fitur tooling baru = minor, perbaikan = patch.
2. `skill version release [patch|minor|major] [--tag]` menaikkan `VERSION` dan memindahkan `## [Unreleased]`
   di `CHANGELOG.md` menjadi `## [x.y.z] - YYYY-MM-DD` (manual: tulis sendiri, sebut versi skill yang berubah).
3. `skill sync` sampai preflight **GO** atau **GO dengan catatan**.
4. Commit dengan format per skill (`feat(product-prd): ...`, `fix(stack-django): ...`), lalu tag `vx.y.z`.

## 14. Checklist per skill

- [ ] Klaim teknis dicek ke sumber resmi atau diuji; sumber dicatat di CHANGELOG
- [ ] Versi naik sesuai §7 CONVENTIONS dan `last-reviewed` diisi
- [ ] `skill build` 0 error, `skill check content` tanpa HIGH/MEDIUM
- [ ] `skill eval <nama>`: semua case LULUS (cek `evals/last-run.md`)
- [ ] `skill summarize <nama>`
- [ ] `skill sync` lalu `skill check install`: Kedaluwarsa 0, Versi lama 0
- [ ] Entri CHANGELOG dan commit

## 15. Template

Entri CHANGELOG:

```markdown
## [0.16.0] - 2026-12-05

### Changed
- `product-user-story` 2.1.0: <perubahan utama>; <alasan / sumber>.

### Fixed
- `skill eval`: <perbaikan>.
```

Pesan commit:

```text
feat(product-user-story): aturan acceptance criteria terukur (2.1.0)

- tambah checklist AC Given/When/Then
- eval baru: story-without-prd
```

## 16. Praktik terbaik

| Praktik | Alasan |
|---|---|
| Edit hanya di repo, tidak di folder agent | Folder agent ditimpa saat sync |
| Satu skill per perubahan dan per commit | Riwayat `git log -- skills/<nama>` mudah dilacak |
| Jalankan `--dry-run` sebelum perintah yang mengubah folder agent | Melihat dampak sebelum terjadi |
| Patok `ai_model` sebelum membandingkan hasil eval | Model default bisa berubah sendiri |
| Baca `evals/last-run.md`, bukan hanya status di terminal | Grader gagal dan error lingkungan dijelaskan di sana |
| Detail panjang ke `references/`, SKILL.md tetap ringkas | Progressive disclosure: agent memuat seperlunya |

## 17. Risiko

| Risiko | Dampak | Mitigasi |
|---|---|---|
| Mengedit salinan di `~/.agents/skills` | Perubahan hilang saat sync | `skill home --apply`; skill `meta-skill-library` mengarahkan AI ke repo |
| Case eval TIDAK TERUJI dianggap lulus | Skill rusak lolos | Status `belum lengkap`; perbaiki lingkungan dulu |
| Skill lama tetap aktif di folder agent | Agent memilih skill yang salah | `skill check install` + `skill tidy` setelah sync |
| Mengarsipkan skill yang penggantinya belum terpasang | Agent kehilangan kemampuan | Baca alasan `PERHATIAN` di rencana `tidy`; `skill tidy restore` |
| CHANGELOG tidak sesuai format | Preflight NO-GO | Judul `## [x.y.z] - tanggal` |
| bash WSL dipakai untuk eval | `scaffold failed` | Git Bash di depan PATH |
