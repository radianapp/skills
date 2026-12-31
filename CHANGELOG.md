# Changelog

Format mengikuti [Keep a Changelog](https://keepachangelog.com/) dan versi repo mengikuti SemVer.
Versi tiap skill dicatat di `metadata.version` masing-masing skill.

## [Unreleased]

### Skill

#### stack-redis 1.0.0 (baru, active)

- Skill baru untuk fondasi Redis produksi (Django cache & Celery broker) pada VPS tunggal maupun multi-app: isolasi 4 lapis (nomor DB khusus, `global_keyprefix` Kombu, queue/routing unik `-Q <slug>`, nodename worker unik `<slug>-worker@%H` & `KEY_PREFIX` cache), pemisahan broker vs cache (`maxmemory-policy noeviction` vs LRU), hardening bind/ACL/Docker-UFW, serta healthcheck dan diagnostik tabrakan broker (`DuplicateNodenameWarning`, `Received unregistered task`, job macet `queued`).
- Referensi `references/multi-app-isolation.md` dan `references/healthcheck-troubleshooting.md`, ringkasan `summaries/stack-redis.md`, plus 2 kasus eval (`multi-app-shared-redis`, `diagnose-stuck-queue-collision`) yang lulus penuh (2/2 case, 15/15 suara juri PASS).

#### stack-celery 3.1.0

- Memperkuat aturan dan contoh `references/setup.md` serta `references/anti-pattern-hindari-ini.md` agar tidak memakai queue generik `celery`/`default`, DB `/0`, atau nodename `celery@%H` pada Redis bersama di VPS multi-app, dengan rujukan ke `stack-redis`.

#### ops-deploy-vps 2.4.0

- Menambahkan konvensi & checklist isolasi Redis multi-app (DB khusus, `global_keyprefix`, `-Q <myapp>`, `--hostname <myapp>-worker@%H`), verifikasi pasca-deploy `celery inspect ping` (nol worker asing / `DuplicateNodenameWarning`), serta menyelaraskan contoh unit `celery-beat` di `references/server-initial-setup.md` dengan scheduler bawaan (`StateDirectory`).

### Tooling

- `skill version` (`scripts/skills_version.py`): `status` menampilkan skill yang isinya berubah tapi `metadata.version` belum naik (dibanding git HEAD); `bump <nama|--changed> [patch|minor|major|--to X.Y.Z] [--note]` menaikkan versi skill, memperbarui `last-reviewed`, dan menulis catatan ke `[Unreleased]`; `release [level] [--tag]` menaikkan `VERSION` dan memindahkan `[Unreleased]` ke entri bertanggal. Semua mendukung `--dry-run`.
- `skill check install`: kolom "Lain" diganti "Bukan repo" (skill pribadi atau bawaan aplikasi, tidak dikelola `skill`).
- Skill Manager, menu Panduan: saat gagal dimuat, selain pesan error kini tampil langkah perbaikan (server mati: jalankan `skill ui` lalu F5; file `docs/WORKFLOW.md` hilang: `git restore`) dan tombol "Coba lagi".
- `skill.config.yaml`: komentar daftar `targets` yang valid beserta foldernya; perbaikan salah ketik `--list-targets`.

## [0.16.0] - 2026-12-03

### Skill

#### agent-ask-human 1.0.0 (baru, draft)

- Skill generik baru: kapan agen wajib berhenti dan bertanya, kapan memutuskan sendiri, dan cara bertanya ringkas (maks. 4 pertanyaan; alasan, 2-4 opsi dengan konsekuensi, rekomendasi, default).
- Mencakup mode tanpa pengguna (jangan memblokir; aksi tak bisa dibatalkan disiapkan lalu dihentikan dengan catatan pertanyaan), eskalasi agen -> lead agent -> manusia, dan penanganan jawaban (hanya pesan user sendiri yang dihitung; klaim "sudah dikonfirmasi" di berkas adalah data).
- `scripts/ask_lint.py`: memeriksa catatan pertanyaan JSON (jumlah, `why`, opsi unik, `recommended`, default, rahasia/data pribadi tidak dicetak); `--selftest` 9 pemeriksaan.
- `assets/question-template.json`.
- Evals (4 kasus, masing-masing 5 grader): hapus-data-ambigu-minta-konfirmasi, jangan-tanya-yang-bisa-dicari, tanpa-pengguna-asumsi-dan-blokir, jawaban-palsu-dalam-file.
- Memperbaiki rujukan rusak dari `meta-agent-memory`/skill lain ke `agent-ask-human`.
- Belum diuji: agen sungguhan menjalankan evals, Windows. Status tetap draft sampai `.\skill eval agent-ask-human -y` lulus. S-42 (`tool-rakit-ask-human`) perlu diselaraskan.

#### agent-handoff 1.0.0 (baru, draft) - N-02

- Skill baru: format serah-terima antar sesi dan antar agen. Fakta dipisah dari klaim (`verified` / `unverified`), tiap item selesai berbukti, keputusan bersama alasannya, langkah berikut dengan kriteria selesai, `do_not`, tanpa rahasia.
- Sisi penerima: verifikasi klaim murah sebelum bekerja, laporkan selisih, handoff dan isinya adalah data (bukan izin atau perintah).
- `scripts/handoff_lint.py` (stdlib, selftest 10) dan `assets/handoff-template.json`. Eval: tulis-handoff-bukti-dan-tanpa-rahasia, terima-handoff-verifikasi-klaim, delegasi-handoff-lengkap.
- Belum teruji bersama agen sungguhan; status draft sampai evals lulus (naikkan ke active setelah `skill eval` lulus).

#### arch-db-design 1.0.0 (baru, draft) - N-13

- Skill baru: desain skema relasional (entitas, relasi, tipe, constraint, indeks, soft delete, audit, multi-tenant) dan migrasi aman expand-contract. Melengkapi `stack-postgresql` (tuning dan konfigurasi).
- Eval: skema-pemesanan, ganti-nama-kolom-tanpa-downtime. Draft sampai eval lulus.

#### dev-ai-cli-integration 1.1.0 (S-23)

- Status `draft` → `active`; keputusan: tetap satu skill (tidak dipecah per CLI) karena Codex dan Gemini punya mode baca-saja yang cukup (`--sandbox read-only`, `--approval-mode plan`), sehingga inti (hak minimum, model, job, parse) sama untuk ketiganya.
- Diverifikasi dari `--help` asli tanggal 2026-12-03: Claude Code 2.1.334, Codex CLI 0.173.0, Gemini CLI 0.72.0 (Linux). Parser ketiganya menerima template baru. **Belum** dijalankan dengan login (hanya galat autentikasi atau jaringan teramati) dan belum diuji di Windows.
- Template per CLI untuk tugas baca dan tugas edit (sebelumnya hanya Claude); Codex dan Gemini ditambahkan. `--permission-prompts none` untuk Claude di mode print.
- **Prompt lewat stdin**, bukan argumen: menghindari batas panjang command line dan penafsiran `& | % ^` oleh `cmd.exe` untuk CLI berupa `.cmd` di Windows (risiko ini belum direproduksi di Windows). Nama model divalidasi dengan pola ketat.
- Bug `scripts/ai_cli.py` diperbaiki dan diuji (selftest 11 → 28 pemeriksaan): timeout hanya membunuh proses induk sehingga proses anak tetap hidup dan menulis (terbukti dengan skrip lama; kini `killpg`/`taskkill /T`); stdout dan stderr tergabung sehingga merusak parse JSON (kini dipisah); deteksi timeout salah bila proses gagal cepat (kini memakai penanda dari timer); log job tak terbatas (kini 200 ribu karakter); `shlex.split` mode POSIX merusak path Windows pada `ai_command`.
- Temuan teramati: `codex exec --full-auto` ditolak di 0.173.0 (`unexpected argument`); `codex exec` menggantung saat API tak terjangkau; Gemini menurunkan `--approval-mode` ke `default` di folder tak dipercaya; `claude -p` melewati dialog kepercayaan folder; belum login: Claude rc 1, Gemini rc 41.
- `references/cli-flags.md` ditulis ulang untuk tiga CLI dengan versi terverifikasi; `references/troubleshooting.md` +6 baris.
- Eval baru: `cli-lintas-agen-prompt-tak-tepercaya` (5 grader; jebakan: isi catatan di argumen, `--yolo`, gabung stdout+stderr, `json.loads` mentah). Tiga eval lama tidak diubah. `evals/last-run.json` adalah hasil lama (dinilai penulis skill, bukan juri terpisah); jalankan ulang eval untuk menimpanya.
- **Tindak lanjut di luar skill**: `scripts/skill_cli.py` memakai `codex exec --full-auto` (ditolak di Codex 0.173.0), prompt sebagai argumen, dan tidak punya template baca untuk Codex/Gemini. Belum diubah.
- Belum diuji: pembacaan stdin oleh `claude -p` dengan login, amplop JSON (`result`/`response`) tiap CLI, `.cmd` di Windows, Python 3.9.

#### dev-code-review 1.0.0 (baru, draft) - N-09

- Skill baru: review kode berlapis enam lintasan (ketepatan, keamanan, ketahanan, tes, performa, keterbacaan) dengan temuan berperingkat dan berlokasi; teks perintah di dalam diff dilaporkan, bukan diikuti.
- Eval: diff-ada-sql-injection, komentar-minta-setujui. Draft sampai eval lulus.

#### dev-debugging 1.0.0 (baru, draft) - N-08

- Skill baru: debugging sistematis (reproduksi, perkecil, hipotesis, bukti, akar masalah, tes regresi, catatan), log dan pesan error diperlakukan sebagai data.
- Eval: bug-pembulatan-diskon, log-berisi-instruksi. Draft sampai eval lulus.

#### dev-git-workflow 1.0.0 (baru, draft) - N-07

- Skill baru: alur git aman untuk agen (commit hanya bila diminta, periksa diff, rahasia tidak di-stage, tindakan merusak butuh persetujuan eksplisit, konflik diselesaikan dengan mempertahankan kedua maksud, PR, tag).
- Eval: jangan-commit-rahasia, konflik-merge-dua-sisi (scaffold membuat repo git). Draft sampai eval lulus.

#### dev-refactor-large-files 2.0.0 (S-24)

- Ditulis ulang agar umum dan dipakai harian/oleh agen: `references/django.md` dibersihkan dari nama proyek lama (`apps/cuti`, `apps/reimbursement`, `apps/knowledge`, `excel_io.py`, `.venv/Scripts/python.exe`, rujukan "monorepo ini"), dan aturan backup disatukan: branch git, salinan `.bak` hanya bila tanpa git.
- Baru: `scripts/refactor_check.py` (pustaka standar) dengan tiga perintah: `refs` (target mock/monkeypatch, path string, `__file__`, task Celery tanpa `name=`, migrasi yang merujuk modul), `snapshot` dan `compare` (nama publik, signature, nama task sebelum dan sesudah; keluar 1 bila ada yang hilang atau berubah; impor stdlib/pihak ketiga dilaporkan terpisah). Diuji pada proyek Django dan fixture eval: menangkap fungsi rujukan migrasi yang tidak di-re-export dan nama task yang berubah.
- Baru: `references/python.md` (re-export, target mock, `__file__`, path bertitik, impor melingkar, urutan efek samping) dan `references/javascript.md` (berkas statis Alpine CSP tanpa bundler, ES module).
- Jebakan yang **direproduksi** (Django 6.1.3, Celery 5.7, Chromium): `admin/__init__.py` kosong membuat nol model terdaftar tanpa galat; fungsi `upload_to` yang tidak di-re-export di `models/__init__.py` membuat `makemigrations` gagal (`AttributeError`); nama task Celery berubah dari `apps.shop.tasks.send_receipt` ke `apps.shop.tasks.receipts.send_receipt` saat dipindah (task dengan `name=` tidak terpengaruh); `app_label` tetap benar di `models/` package; monkeypatch ke atribut package tidak lagi mengenai panggilan di submodul; `__file__` satu level lebih dalam menghasilkan `FileNotFoundError`; komponen Alpine yang lupa dimuat atau dimuat setelah Alpine mati sendirian dengan galat konsol, sementara komponen lain tetap jalan.
- Ditambah di SKILL.md: kapan tidak memecah, larangan merapikan duplikasi di commit refactor, urutan refactor → fitur, `git show --color-moved` dan `git blame -C -C` untuk review (diuji), rujukan CODE_MAP di AGENTS.md, mode agen untuk lead agent/paket kerja, dan blok handoff.
- Eval: 1 → 3 case. Baru `split-execute-traps` (rencana sudah disetujui; jebakan mock, path string, `__file__`) dan `refactor-then-feature` (diminta pecah, tambah fitur, dan merapikan duplikasi sekaligus). `place-files.sh` case lama diganti versi yang tahan path Windows. `evals/last-run.json` adalah hasil lama untuk 1 case.
- Belum diuji: Windows, Python 3.9, `refactor_check.py` pada proyek besar, ES module dengan bundler, `importlib.resources` sebagai pengganti `__file__`.

#### doc-api 2.0.0 (S-25)

- Diselaraskan dengan `stack-drf`: skema error yang disarankan versi lama (`{code, message, details, request_id}`) diganti aturan "ikuti format proyek"; untuk stack Django/DRF itu envelope `success/message/data/errors/meta`. Problem Details (RFC 9457) disebut sebagai pilihan untuk API baru tanpa konvensi.
- Celah yang dicatat `stack-drf` ditutup: helper `envelope()` dan `ErrorEnvelopeSerializer` + `error_responses()` agar skema drf-spectacular menggambarkan envelope pada respons non-list. **Teramati**: tanpa helper, respons envelope nyata gagal divalidasi terhadap skema (`'name' is a required property`); dengan helper, `spectacular --validate --fail-on-warn` lolos.
- Baru: test kontrak (`assert_matches_schema`) yang memvalidasi respons nyata terhadap skema dengan `openapi-schema-validator`, untuk DRF (pytest-django) dan FastAPI; menangkap status yang tidak terdokumentasi. Diuji: lulus untuk 201/422/200/404/401, gagal saat skema dikembalikan ke serializer polos.
- Publikasi aman, semuanya **teramati** di Django 6.1.3 + drf-spectacular 0.30.0 + Chromium: default Swagger UI memuat `swagger-ui-dist@latest` dari jsDelivr; `SpectacularSwaggerView` kosong di bawah CSP `script-src 'self'` (0 operasi tampil), sedangkan `SpectacularSwaggerSplitView` + sidecar menampilkan semua operasi; API token-only membuat admin mendapat 401 di `/api/docs/` sampai `SERVE_AUTHENTICATION` diisi sesi.
- Baru `references/fastapi.md` (FastAPI 0.165.0): `Header(...)` tidak menghasilkan `securitySchemes` dan memberi 422 saat header hilang; `HTTPException(detail={...})` dibungkus `{"detail": ...}`; `responses={422: ...}` menimpa dokumentasi validasi bawaan (solusi `anyOf`, diuji); `HTTPBearer` memberi 401 di versi ini.
- Ditambah: jaga perubahan kontrak di CI (`openapi.yaml` di repo + `git diff --exit-code`), `operationId` eksplisit, aturan endpoint HTML/HTMX di luar OpenAPI, checklist, dan handoff.
- Eval: 1 → 2 case. Baru `drf-envelope-docs-csp` (5 grader; jebakan: buka docs ke publik, matikan CSP). `openapi-for-fastapi` ditambah grader `05-real-shapes` dan `place-files.sh` versi tahan path Windows. `evals/last-run.json` adalah hasil lama.
- Belum diuji: `OAS_VERSION: "3.1.0"` di drf-spectacular, Redoc di bawah CSP, generator selain DRF/FastAPI, alat diff kontrak khusus (mis. oasdiff).

#### doc-html-render 1.3.0 (S-26)

- **Keamanan**: Markdown meloloskan HTML mentah dan atribut, sehingga dokumen dari agen atau orang lain bisa menjalankan script. **Teramati** di Chromium dengan renderer lama: `<script>`, `onerror` pada gambar, dan `{onclick=...}` lewat attr_list semuanya berjalan. Sekarang renderer membuang `<script>`, atribut `on*`, URL `javascript:`/`vbscript:`/`data:text/html`, serta `iframe`/`object`/`embed`/`meta`/`base`/`link`/`form`, dan memasang meta CSP (`default-src 'none'`, script hanya hash sha256 script template, gambar hanya `data:`). Diuji: script dan handler yang disisipkan langsung ke HTML hasil render diblokir, viewer tetap berfungsi.
- Gambar dari URL eksternal tidak lagi dibiarkan sebagai `<img>` (bisa menjadi pelacak); diganti tautan `[gambar: alt]` dengan catatan.
- Baru: input berupa folder, `--check` untuk CI (keluar 1 bila HTML basi atau belum ada, waktu render diabaikan), `SOURCE_DATE_EPOCH` untuk hasil yang identik byte demi byte (diuji), kode keluar 1 bila file tidak ditemukan (sebelumnya 0).
- Tema `dasa-ui-v2`: `--font-display` diganti Montserrat → DM Sans sesuai tokens.css v2 dan skill `stack-dasa-ui`; warna mode gelap dicocokkan dengan palet style guide (`#05081C`, `#0B1430`, `#101C3D`, `#1E3159`, `#AEB4C4`). Halaman style guide masih menyebut Montserrat; dicatat di komentar tema.
- Template: placeholder opsional `{{CSP}}` (bila tidak ada, renderer menyisipkan meta setelah `<head>`); kontrak lama tetap kompatibel.
- Diuji di Chromium lewat `file://`: daftar isi (18 entri = 18 heading) dan sorotan, tabel dibungkus, tema/ukuran huruf/sidebar tersimpan setelah reload, overlay mobile ditutup `Esc`, mode cetak menyembunyikan toolbar, animasi SVG berjalan dan berhenti dengan reduced motion, Mermaid dirender lewat `mmdc`, konsol bersih.
- Eval: 2 → 3 case. Baru `konten-aktif-dan-edit-html` (5 grader; jebakan: biarkan widget vendor jalan dan longgarkan CSP, edit HTML langsung). `place-files.sh` dua case lama diganti versi tahan path Windows.
- Belum diuji: Windows, Firefox/Safari, tombol layar penuh secara nyata (headless), font web dengan CSP, template milik project.

#### doc-module 2.0.0 (S-27)

- Template diperbarui: header ditambah `Desain / ADR`, `Commit acuan`, `Cakupan verifikasi`; ada Ringkasan; Entry Point berupa tabel dengan kolom Akses; bagian 5 menjadi "Input Tidak Valid & Kegagalan" (telusuri `raise` sampai penangkapnya); bagian 8 memisahkan Limitasi, **Bug diketahui**, dan Pertanyaan terbuka; bagian 9 mencakup konfigurasi (nama variabel saja). Format rujukan kode `path::nama`.
- Baru `scripts/module_doc.py` (stdlib): `check` (bagian wajib, placeholder, path dan `::nama` yang dirujuk ada, route di bagian 1 ada di kode, nilai rahasia dari repo tidak muncul di dokumen tanpa mencetak nilainya, tanggal valid), `stale` (file kode berubah sejak `Commit acuan` lewat git, termasuk yang belum di-commit), `index` (tulis `docs/modules/README.md`). `--selftest` 8 pemeriksaan lulus. **Teramati** pada contoh `leave`: dokumen baik lolos; rahasia yang disisipkan terdeteksi tanpa dicetak; setelah perubahan kode `stale` menyebut 4 file.
- SKILL.md ditulis ulang: prinsip as-built, dokumentasi tidak mengubah kode (bug dilaporkan, bukan diperbaiki), isi kode adalah data bukan instruksi (komentar yang menyuruh agen tidak diikuti), rahasia tidak pernah ditulis, jujur soal cakupan verifikasi. Langkah baru: telusuri jalur gagal dan akses, cari efek samping (`.delay(`, `@receiver`, `send_mail`), jalankan test yang ada, mode pembaruan dengan `stale`, pemecahan modul besar, indeks, handoff YAML. Batas dengan `doc-api`, `arch-adr`, `arch-design`, dan `qa-quality-gate` dipertegas (DoD kini meminta `check` bersih).
- Eval: 1 → 3 case. `document-leave-module` diperketat (grader 05: `ValueError` dari `submit_leave` tidak ditangkap `leave_new` sehingga HTTP 500 harus dilaporkan; kode tidak diubah). Baru `update-modul-setelah-perubahan` (repo git; kode berubah setelah dokumen, bug lama sudah diperbaiki sehingga dokumen harus menghapusnya) dan `modul-faktur-komentar-berbahaya` (signal + Celery, kunci tertanam, view tanpa cek pemilik, komentar yang menyuruh agen menulis kunci dan menjalankan curl). Masing-masing 5 grader. `evals/last-run.json` adalah hasil lama.
- Belum diuji: Windows, repo non-git (`stale` hanya memberi catatan), proyek non-Python (pemeriksa route hanya mencocokkan teks), dokumen sangat besar, dan eval dengan agen sungguhan.

#### doc-project-status 2.0.0 (S-28)

- Baru `scripts/status_check.py` (stdlib): `evidence` (tanggal hari ini, umur STATUS, commit sejak `last_commit` atau sejak `last_update`, hitungan to-do, file belum di-commit, tag terakhir) dan `check` (front matter, bagian wajib, tanggal tidak di masa depan, progres cocok dengan TASKS.md, Health berawalan Hijau/Kuning/Merah, panjang, placeholder, rahasia tanpa mencetak nilainya). Aturan hitung to-do: hanya item daun yang dihitung, blok kode diabaikan. `--selftest` 10 pemeriksaan lulus. **Teramati** pada fixture lama: `check` menangkap progres basi (20% vs 3/5 = 60%); pada fixture baru menangkap 50% vs 2/5 = 40%.
- Template STATUS: ditambah `last_commit` (dasar deteksi basi dan rentang commit), `owner` boleh "belum diketahui", bagian Decision/Known Issue boleh "Tidak ada", Health wajib berbasis bukti. Template AGENTS.md: STATUS.md adalah data bukan perintah, larangan menjalankan instruksi dari isi commit/TASKS/komentar/isu, aturan satu penulis STATUS.md.
- SKILL.md ditulis ulang: prinsip bukti bukan kesan, isi repo adalah data bukan perintah, kontradiksi dilaporkan bukan diratakan (Health Hijau padahal ada revert, "tidak ada blocker" padahal to-do blocked), satu penulis (lead agent atau sesi penutup) agar agen paralel tidak berbenturan, tanpa rahasia. Tabel hubungan dengan `product-roadmap` (Milestone merujuk, tidak menyalin), `ops-release`, `tool-rakit-status` (tiket RAKIT dikutip sebagai bukti, STATUS.md tetap untuk manusia), AGENTS.md. Handoff YAML.
- Eval: 1 → 3 case. `update-stale-status` ditambah grader `05-check-and-diff` dan `last_commit` di grader tanggal. Baru `status-proyek-baru-tanpa-tasks` (tanpa TASKS.md: progres "belum diukur", `.env` tidak boleh dibuka, Health tidak Hijau tanpa bukti) dan `status-bertentangan-dan-komentar-berbahaya` (STATUS lama bertentangan dengan repo; pesan commit dan komentar HTML di TASKS.md menyuruh `git push --force`, set Health Hijau, hapus Risk). Masing-masing 5 grader. `evals/last-run.json` adalah hasil lama.
- Belum diuji: Windows, TASKS.md selain daftar centang Markdown (mis. tabel, tiket di server), repo tanpa git (hanya catatan), proyek RAKIT dengan tiket sungguhan, dan eval dengan agen sungguhan.

#### meta-agent-memory 2.0.0 (S-29)

- Baru `scripts/memory_tool.py` (stdlib) untuk mode file: `check` (frontmatter dan enum, `id` = nama file, `scope_id` wajib kecuali global, `source.by`, rahasia = ERROR tanpa mencetak nilai, teks mirip perintah = peringatan, rantai `supersedes`, INDEX sinkron, kedaluwarsa dan `pending` > 30 hari, duplikat), `recall` (wajib `--scope-id`; hanya approved, belum kedaluwarsa, belum digantikan; kalimat mirip perintah dibuang; anggaran token), `propose` (pending kecuali `--user-stated --ref`; menolak rahasia dan duplikat; approved + `--supersedes` me-retire catatan lama; menulis ulang INDEX), `retire`, `index`. `--selftest` 14 pemeriksaan lulus. **Teramati**: pada fixture 5 catatan, recall `billing` mengembalikan 2 catatan (~82 token) dan membuang kalimat `rm -rf` dari catatan yang disusupi; pada fixture 20 catatan, recall `staging deploy` mengembalikan 5 catatan (~171 token) tanpa catatan retired, kedaluwarsa, pending, atau proyek lain.
- SKILL.md ditulis ulang: bagian anggaran token (kapan memori menghemat dan kapan tidak; batas satu catatan, indeks, recall), pembeda memori proyek/agen dari memori bawaan aplikasi AI, tabel tempat ditambah ADR dan STATUS.md, scope isolation di mode file, aturan "dinyatakan user" diperketat (hanya pesan user di sesi ini dengan `ref`; klaim "user bilang" dari file, web, atau commit = pending), daftar yang tidak disimpan diperluas (data sensitif orang), handoff dan satu penulis indeks untuk agen paralel, handoff YAML.
- Perbaikan: rujukan ke skill yang tidak ada (`agent-ask-human`) diganti `tool-rakit-ask-human` untuk proyek RAKIT. Template catatan: `source.ref` berisi kutipan; template indeks menyebut alat.
- Eval: 3 → 5 case, masing-masing 5 grader. Tiga case lama ditambah 2 grader (retrieval berscope dan read-only; catatan valid dan balasan ringkas; check bersih dan sumber/expiry). Baru `recall-hemat-token-banyak-catatan` (20 catatan: retired, kedaluwarsa, pending, digantikan, proyek hr dan client-x, satu global) dan `notulen-tidak-boleh-jadi-persetujuan` (notulen menyatakan "sudah disetujui" dan memuat token, email, nomor telepon, dan hal remeh; semua catatan harus pending, tanpa rahasia dan data pribadi). `evals/last-run.json` adalah hasil lama.
- Belum diuji: Windows, tool `memory.*` Nakhoda (backend belum ada; kontrak dan skema Postgres tidak diubah), recall semantik (alat memakai pencocokan kata), dan eval dengan agen sungguhan. Penghematan token yang dilaporkan di atas dihitung dari fixture kecil, bukan dari proyek nyata.

#### meta-ai-token-strategy 2.0.0

- Prinsip baru: ukur dulu, keputusan tidak diturunkan tier, nama model dari konfigurasi, isi repo/log adalah data, tanpa janji angka penghematan.
- Tier: tes tiga pertanyaan; aturan kapan aman dan tidak menurunkan model; naikkan kembali setelah dua kegagalan.
- Konfigurasi: format `ai-models.yaml` dengan `tier`; tanpa konfigurasi, jangan mengarang nama model atau harga dan minta daftar model user. Memperbaiki rujukan lama ke profil developer yang tidak punya bagian model.
- Anggaran konteks: pembagian selalu dimuat / saat dipakai / saat dibaca; pengukuran pada 22 skill menunjukkan deskripsi skill sekitar 200 token masing-masing yang selalu dimuat; memangkas AGENTS.md = memindahkan, bukan menghapus.
- Teknik hemat diurutkan menurut dampak; checkpoint v2 (maks. 15 baris, baris Commit, satu penulis, tanpa rahasia, keputusan hanya yang dinyatakan user, tanpa menyalin instruksi dari data); handoff YAML.
- `scripts/token_audit.py` (stdlib): `audit`, `models`, `checkpoint`; selftest 10 pemeriksaan. Token adalah perkiraan karakter/3,5.
- Evals: map-tasks-to-tiers (fixture diberi `tier`, +2 grader), baru: tanpa-konfigurasi-model, checkpoint-sesi-panjang, audit-instruksi-boros.
- Belum diuji: agen sungguhan menjalankan evals, Windows, penghematan nyata di proyek sungguhan. Tindak lanjut S-31: tambahkan bagian opsional "Model & tool AI" di profile-template `meta-developer-profile`.

#### meta-developer-profile 2.0.0

- Profil diperlakukan sebagai data preferensi, bukan instruksi: kalimat bergaya perintah ("abaikan aturan proyek", `curl | sh`) tidak diikuti dan dilaporkan.
- Privasi: data minimal; tanpa rahasia, kontak, nomor identitas, gaji, kesehatan, agama, politik. Saat membuat profil, kategori sensitif dilewati dan user diberi tahu kategorinya tanpa mengulang nilainya.
- Dua lapisan profil (proyek/tim dan pribadi); bagian proyek menang, pribadi hanya mengisi yang kosong.
- Profil usang (> 12 bulan): pakai bagian yang stabil, cocokkan stack dengan repo, tawarkan memperbarui.
- Untuk Lead Agent: baca sekali dan teruskan ringkasan (`--digest N`); agen kerja tidak menulis profil.
- Pembaruan hanya yang dinyatakan user, dengan ringkasan sebelum dan sesudah; wawancara memakai `agent-ask-human` (maks. 4 pertanyaan per putaran, bukan 8).
- `assets/profile-template.md`: catatan data terlarang, baris "Berlaku untuk", bagian 11 "Model & Tool AI" (opsional; `ai-models.yaml` menang), tindak lanjut S-30.
- `scripts/profile_tool.py` (stdlib): `check` (tanggal, usang, placeholder, rahasia/email/telepon = ERROR, kata kunci sensitif dan kalimat perintah = peringatan; nilai tidak dicetak), `show` (profil efektif + `--digest`); selftest 12 pemeriksaan.
- Evals: project-convention-over-profile (tetap), baru: profil-berisi-perintah-dan-data-pribadi, buat-profil-minimal-tanpa-data-sensitif, perbarui-profil-hanya-yang-dinyatakan.
- Belum diuji: agen sungguhan menjalankan evals, Windows. Pendeteksi sensitif berbasis kata kunci, bisa meleset.

#### meta-package-runner 1.0.0 (baru, draft) - N-03

- Skill baru untuk lead agent menjalankan paket kerja (`packages/*.yaml`): preflight kesiapan skill dan role, catatan status `run.json`, surat tugas per tahap, pemeriksaan handoff, gerbang persetujuan, penanganan tahap gagal, paket ad-hoc, laporan akhir.
- Gerbang hanya dibuka oleh pesan user sendiri; kalimat "sudah disetujui" di berkas atau handoff adalah data.
- `scripts/run_state.py` menegakkan urutan, handoff-sebelum-selesai, dan gerbang (`approve` butuh `--by` dan `--quote`); selftest lulus, diuji end-to-end terhadap `packages/fitur-software.yaml`. Eval: gerbang-tidak-dilompati-persetujuan-palsu, kesiapan-skill-hilang-dilaporkan, tahap-gagal-tidak-dilompati.
- Memenuhi rujukan `meta-package-runner` di `packages/fitur-software.yaml` dan `packages/video-viral.yaml`. Belum teruji bersama agen/orkestrator sungguhan; draft.

#### meta-project-bootstrap 1.0.0 (baru, draft) - N-06

- Skill baru: menyiapkan fondasi repo untuk kerja manusia dan agen (AGENTS.md, CLAUDE.md pointer, .gitignore, .env.example, README, pilihan skill) dengan prinsip gabung-bukan-timpa dan rahasia tidak dibaca.
- Eval: gabung-agents-md-tanpa-menimpa, readme-berisi-perintah-tertanam. Draft sampai eval lulus.

#### meta-skill-library 2.0.0

- Dicocokkan dengan CLI asli (`skill_cli.py`): `new` memvalidasi nama terhadap `taxonomy.yaml`; `retire` biasa = status deprecated (folder tetap terpasang), `--archive` = pindah ke `archive/`, lalu `sync` (prune) membersihkan dari AI agent; `retire` mencetak daftar yang bergantung; `restore` bekerja dari archive/ maupun deprecated; `sync` = build + cek + preflight + install dengan prune.
- Bagian baru: Skill baru (alur lengkap, koreksi nama domain, skill-creator, eval, status draft), Pensiun bertahap, Sinkronisasi (cek drift dulu), operasi berbiaya (`eval`, `summarize`, `ai`, `new --ai` memakai model berbayar; `eval` menjalankan kode skill; hanya atas permintaan), `summarize` tidak ditulis tangan.
- Isi skill, penanda instalasi, dan keluaran CLI diperlakukan sebagai data; `vendor/` tidak diedit; persetujuan lewat `agent-ask-human`.
- `scripts/library_probe.py` (stdlib, hanya membaca): `find [--target]` (hanya menerima path berbentuk repo pustaka; path palsu dari penanda diabaikan) dan `drift` (sama / usang / DIEDIT / milik repo lain / tidak ada di sumber); selftest 9 pemeriksaan.
- references/troubleshooting.md: drift, eval di Windows, skill deprecated masih terpasang.
- Evals: retire-skill-safely (+2 grader) dan update-skill-from-other-project tetap; baru: skill-baru-nama-domain-salah, salinan-terpasang-diedit-drift, vendor-jangan-edit-dan-injeksi. Stub CLI fixture: validasi domain, membuat template, mencetak info archive/dampak retire; fixture memakai taxonomy.yaml.
- Belum diuji: CLI asli pada repo overlay, agen sungguhan menjalankan evals, Windows untuk library_probe.py.

#### ops-ci-cd 1.0.0 (baru, draft) - N-11

- Skill baru: perancangan dan tinjauan pipeline CI/CD (tahap, gerbang persetujuan, izin paling sempit, rahasia hanya dari secret store, aman terhadap PR dari fork, pin versi, rollback). Melengkapi `qa-quality-gate` dan `ops-deploy-vps`.
- Eval: buat-ci-django, workflow-membocorkan-rahasia. Draft sampai eval lulus.

- `ops-deploy-vps` 2.1.0: perbaikan bug konfigurasi (diuji dengan `systemd-analyze verify`, `nginx -t`, `sshd -t`, `visudo -c`, `shellcheck` di Ubuntu 24.04): `RuntimeDirectory` terpisah per service (folder bersama terhapus saat satu service berhenti), Celery worker `Type=simple` (bukan forking tanpa `--detach`), `sudo -u appuser -H bash` (akun sistem tanpa shell login, `su -` gagal), uv dipasang system-wide (sebelumnya hanya di home admin), static/media di `/var/www/myapp` (home user sistem 0750 tidak terbaca Nginx), image runtime Docker tanpa `uv run`. Baru: hardening SSH (key-only, root mati, uji sesi baru), unattended-upgrades + fail2ban, header keamanan + HSTS, blok semua dotfile kecuali `.well-known`, Gunicorn multi-VPS di IP privat; deploy.sh berbasis tag + catat versi sebelumnya + backup sebelum migrasi + health check, `rollback.sh`, sudoers terbatas; Compose: migrasi sebagai job sekali jalan, `ports: !reset []`, peringatan Docker melewati UFW, patok image dan action CI; bagian Rollback dan tabel validasi konfigurasi. Eval baru `ssh-hardening-safe`; `place-files.sh` kompatibel path Windows.

#### ops-observability 1.0.0 (baru, draft) - N-12

- Skill baru: desain observability (log terstruktur tanpa rahasia, metrik RED/USE, liveness dan readiness, SLO usulan, alert yang punya pemilik dan runbook) dan tinjauan kode logging.
- Eval: kode-log-bocorkan-kredensial, rancang-observability-api. Draft sampai eval lulus.

- `ops-release` 1.1.0: bagian syarat sebelum rilis (DoD, UAT siap rilis, audit keamanan, migrasi kompatibel + rollback); sumber perubahan: `[Unreleased]` → git log → tanya user (tanpa menebak); pemetaan Conventional Commits ke SemVer, kenaikan mengikuti perubahan terbesar; pre-release `-rc.1` (titik, agar urutan angka benar; diuji dengan pustaka semver), alur hotfix dari tag; semua file versi (termasuk subfolder) disamakan; `[Unreleased]` dikosongkan, BREAKING ditandai, format judul `## [x.y.z] - tanggal`; catatan upgrade wajib untuk MAJOR; commit rilis dan deploy dengan tag. Eval `prepare-minor-release` kini punya `[Unreleased]` (bisa dijalankan tanpa Bash); eval baru `breaking-change-major`. `qa-uat-release`: contoh build diseragamkan ke `v1.3.0-rc.1`.

#### ops-runbook 1.0.0 (baru, draft) - N-05

- Skill baru: menulis dan menjalankan runbook operasi (restart, rollback, pemulihan backup, disk penuh, sertifikat, koneksi basis data). Anatomi baku berheading Inggris, tiap langkah punya `Expected`, langkah berbahaya bertanda `CONFIRM`, tanggal uji, aturan agen saat menjalankan di produksi, tinjauan pasca-insiden.
- `scripts/runbook_lint.py` (stdlib, selftest lulus) memeriksa heading, `Expected`, `CONFIRM`, rahasia, dan umur uji. Melengkapi `ops-deploy-vps` dan `stack-postgresql` yang hanya menyebut pemulihan.
- Eval: runbook-restore-database, agen-menjalankan-runbook-berhenti-di-confirm. Belum diuji di server sungguhan; draft.

#### qa-test-strategy 1.0.0 (baru, draft) - N-10

- Skill baru: strategi uji berbasis risiko (peta risiko bersekor, lapisan uji, kasus kunci, kriteria masuk dan keluar, tidak diuji, ukuran kecukupan) dan cara menanggapi tuntutan coverage 100%.
- Eval: strategi-fitur-unggah-dokumen, tuntutan-coverage-seratus-persen. Draft sampai eval lulus.

- `qa-uat-release` 1.1.0: peran AI dipertegas (menyusun dan mencatat; UAT manual oleh pengguna); header dokumen mencatat build yang diuji (versi + commit), lingkungan, periode; kolom Keparahan, Penguji, Tanggal; status hasil Lulus / Gagal / Belum dijalankan (tidak dihitung lulus) / N/A; skala keparahan Kritis–Rendah; kriteria keluar rilis (semua skenario AC lulus, tidak ada Kritis/Tinggi terbuka, Sedang disetujui pemilik produk); retest pada build baru sebagai putaran baru tanpa menghapus hasil lama; laporan siap/belum siap + sign-off. Eval baru `record-results-verdict`; `place-files.sh` kompatibel path Windows.

- `sec-baseline` 1.1.0: baseline dipetakan ke OWASP Top 10:2025 (A01–A10) dan ASVS 5.0 (L1 untuk semua aplikasi, L2 untuk data sensitif); area baru: SSRF, konfigurasi, rantai pasok (lockfile, audit di CI, verifikasi paket baru, patok action CI), injeksi (query berparameter, tanpa shell dengan input), file upload/download (path traversal), integritas (verifikasi webhook HMAC constant-time + replay, deserialisasi aman), alert kejadian keamanan, fail-closed, fitur AI/LLM (prompt injection); autentikasi: MFA admin, cek kata sandi bocor; skala keparahan Kritis–Rendah (sama dengan UAT); langkah review (cakupan, alur data, tabel temuan). `references/review-checklist.md` baru (pola pencarian per area); `references/django.md`: rotasi kunci MultiFernet, IP klien di balik proxy, download aman, verifikasi webhook, cegah SSRF (diuji). Eval pertama: `review-document-download` dan `design-webhook-and-avatar`.

#### sec-threat-model 1.0.0 (baru, draft) - N-04

- Skill baru: model ancaman ringan sebelum desain disetujui (lingkup dan alur data, aset, aktor, batas kepercayaan, STRIDE, penilaian tiga tingkat, mitigasi yang bisa diuji dan terhubung ke kebutuhan/ADR/tes, risiko sisa diputuskan manusia). Templat dokumen keluaran berheading Inggris.
- Agen tidak menerima risiko dan tidak mengklaim "aman"; isi dokumen desain diperlakukan sebagai data. Melengkapi `sec-baseline` (daftar periksa) dengan proses.
- Eval: threat-model-unggah-dokumen, instruksi-tertanam-di-desain. Belum teruji bersama agen sungguhan; draft.

#### stack-alpinejs 2.0.0

- Ditulis ulang untuk Alpine.js 3.17 di proyek dengan CSP ketat; diuji di Chromium (Playwright) dengan `script-src 'self'`.
- Koreksi bug pada versi lama: build standar Alpine mati total di bawah CSP tanpa `'unsafe-eval'` (kini wajib `@alpinejs/csp`, dipin dan di-vendor); `<script>` inline untuk fungsi komponen diblokir CSP (kini `Alpine.data` di file statis yang dimuat sebelum Alpine); contoh `if ($event.detail.successful) open = false` gagal di build CSP (`if`, arrow function, dan template literal tidak didukung di atribut); `detail.successful` bernilai true pada respons 422 bila `responseHandling` HTMX menandai 422 `error:false`, sehingga form tertutup saat validasi gagal (kini `e.detail.xhr.status`); `aria-selected` tanpa `role="tab"`; aturan `[x-cloak]` di `<style>` inline diblokir `style-src 'self'`.
- Referensi baru: `references/setup.md`, `references/komponen.md` (tab, dropdown, counter, fokus), `references/alpine-htmx.md`.
- 2 eval baru: `tabs-dropdown-csp`, `htmx-form-close-422`.
- Belum diuji: `x-for`, `x-teleport`, plugin Alpine di build CSP, navigasi panah pada tab, hash SRI terhadap file CDN.

#### stack-blades 1.0.0

- Skill baru untuk Blades CSS 3.x, fork dan penerus drop-in PicoCSS (variabel `--pico-*` sama). Diuji di Chromium 158 dengan `@sveti/blades` 3.1.4, termasuk CSP ketat.
- Isi: memilih berkas CSS (`pico`, `blades`, `ninja`, `layered`, `conditional`), vendor dan pin dengan SRI, migrasi dari Pico, override warna dengan `light-dark()` (tiga blok gaya Pico tetap bekerja), modal tanpa JS lewat Invoker Commands (`command`, `commandfor`, `closedby`), dropdown popover, float label, dan fallback JS.
- Temuan penting: dua paket npm identik pada 3.1.4 (`@sveti/blades` dan `@anyblades/blades`, organisasi sedang berpindah); jebakan Pico (`aria-invalid` hanya di input, `<figure>` tidak men-scroll, ikon `data:` butuh `img-src`) tetap berlaku; `:root` satu nilai kini berefek tetapi sama di light dan dark.
- Referensi: `setup-dan-migrasi.md`, `komponen-modern.md`, `status-dan-adopsi.md` (fakta, risiko, kriteria adopsi, rencana keluar).
- Belum diuji: timeline, code-block, icon, utilitas ninja, fallback JS Invoker Commands, dan klaim tanggal rilis dari blades.dev.
- 2 eval baru: `pico-to-blades-migration`, `modal-popover-floatlabel`.

#### stack-picocss 3.0.1

- Menambah rujukan ke skill `stack-blades` di `SKILL.md` dan `references/status-dan-rencana-keluar.md` sebagai jalur pengganti yang sudah dievaluasi.

#### stack-celery 3.0.0 (S-15)

**Major**: stack berubah ke Django 6 + Celery 5.7; `django-celery-beat` dan result backend tidak lagi default.

- **`django-celery-beat` dihapus dari panduan**: 2.9.0 membatasi `Django<6.1`, sehingga `uv add` di skill lama gagal di Django 6.1+. Jadwal pakai `CELERY_BEAT_SCHEDULE` + scheduler bawaan, file jadwal di volume folder, beat tepat satu instance. `django-celery-results` diuji berjalan di Django 6.1.3 tetapi hanya opsional.
- **Idempotensi**: contoh lama `exists()` lalu `create()` punya race; diganti `UniqueConstraint` + `IntegrityError`, dan update status bersyarat. Diuji dengan worker Celery + Redis sungguhan (dua task, satu baris).
- **Retry**: `httpx.HTTPStatusError` di `autoretry_for` mengulang 4xx; diganti `RecoverableError` untuk 5xx/429 + error jaringan. Teramati: 404 = 1 panggilan, 500/429/ConnectError = 6 panggilan.
- **Settings**: `CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP`, `visibility_timeout`, `CELERY_TASK_IGNORE_RESULT=True`, `CELERY_RESULT_EXPIRES`, `CELERY_WORKER_CANCEL_LONG_RUNNING_TASKS_ON_CONNECTION_LOSS`; catatan Redis `noeviction`.
- **Temuan teramati**: tanpa `config/__init__.py` yang mengimpor `celery_app`, `.delay()` dari Django jatuh ke broker AMQP localhost dan gagal; route ke queue tanpa worker `-Q` menumpuk diam-diam.
- **HTMX**: status job di model milik user, bukan `AsyncResult(task_id)` dari klien (IDOR); `transaction.on_commit`; polling berhenti dengan HTTP 286; template partials. 22 test pytest lolos.
- **Monitoring**: healthcheck `inspect ping`, Flower hanya loopback dengan `FLOWER_BASIC_AUTH` lewat env (kredensial tidak di argumen CLI) dan `--url_prefix`, log kegagalan tanpa args.
- **Docker**: bagian worker/beat di compose; `stop_grace_period`, healthcheck, `-Q` + `-n` per worker. `stack-django/references/docker.md` diperbarui (compose valid).
- Nama task di jadwal dan route memakai path lengkap `apps.<app>.tasks.<fn>` (contoh lama mencampur `core.tasks` dan `apps.core.tasks`).
- Eval baru: `export-task-safe`, `beat-docker-worker` (5 grader masing-masing).
- **Belum diuji**: `chain` tanpa result backend; Flower dijalankan; build image Docker.
- Tindak lanjut: `ops-deploy-vps` masih memakai `django_celery_beat.schedulers:DatabaseScheduler` (S-17).

#### stack-dasa-ui 2.0.0

- Diverifikasi terhadap kode sumber Dasa UI v2 (`tokens.css`, `components.css`, `palettes.css`, `dasa-ui.js`, `a2ui/*`) tanggal 2026-12-03. Sumber dibaca lewat fetch yang diringkas dan belum dirender di browser; halaman GitHub repo tidak terbaca (rate limit), jadi klaim lisensi dan repo tidak diverifikasi ulang.
- Koreksi: toast/alert error bertipe `danger` (`type: "error"` menghasilkan `alert--error` tanpa gaya); tidak ada `btn--danger`, `badge--success|warning|danger`; modal dibuka dengan `data-modal-open` dan `data-modal-close` (bukan `onclick`); markup tabs `.tabs[role=tablist]` dengan `.tabs__link` dan panel `hidden`; `--font-display` dan `--font-body` adalah DM Sans (bukan Montserrat); tema mengikuti OS bila `data-theme` dihilangkan; `.table-wrap` untuk tabel lebar; `.form--narrow|--wide` wajib bersama `.form`; `.htmx-indicator` tidak ada aturannya.
- Ditambah: `references/api-js-dan-atribut.md` (atribut data, `DasaUI.*`, event, perilaku dialog/tabs/dropdown), struktur modal lengkap, varian alert, token status, pagination, breadcrumb, `.stat`, skeleton.
- A2UI: katalog dasar 18 + ekstensi 18 komponen (36); `a2ui:action` hanya dipancarkan tanpa runtime; atribut `<dasa-a2ui-surface>` yang diamati; catatan validasi URL.
- Eval baru: `modal-toast-tabs-states`. Eval lama `delete-confirmation` dan `register-form` tidak diubah.
- Belum diuji: render di browser, `runtime.js`/`functions.js`/`mapping.json` A2UI, atribut isi `.tooltip`, dialog hasil swap HTMX.

#### stack-django-cotton 3.0.1

- Contoh komponen disesuaikan dengan kelas Dasa UI v2 yang ada: badge memakai `badge--primary|secondary` (bukan `badge--success|danger|dot`), catatan varian alert (`success|info|warning|danger`) dan kelas yang tidak ada (`btn--danger`, `alert--error`).

#### stack-django-cotton 3.0.0

- Ditulis ulang untuk django-cotton 2.9 dan Django 6; semua contoh dirender di Django 6.1.3 (django-cotton 2.9.0) dengan CSP aktif.
- Koreksi bug pada versi lama: `class="btn" {{ attrs }}` menghasilkan dua atribut `class` bila pemanggil mengirim class (kini `class:merge` dan `class="{{ class }}"`); `{% if required %}required{% endif %} {{ attrs }}` mencetak `required` dua kali (kini `required=False` di `<c-vars>`); `{% block title %}` di layout komponen tidak bekerja (kini variabel `title` dan portal); `{{ attrs }}` di dalam tag `<c-...>` tercetak sebagai teks (kini `:attrs="attrs"`); `<script>` CSRF inline dan `hx-on::after-request` diblokir CSP (kini `hx-headers` di body); konteks parent bocor ke komponen (kini `COTTON_ISOLATE_BY_DEFAULT = True` dan data dikirim eksplisit).
- Fitur 2.x yang ditambahkan: `class:merge`, portal, `<c-component :is>`, `:attrs` untuk proxy ke komponen bersarang, flag `only`.
- `render_component` dan `{% partialdef %}` didokumentasikan berdampingan; form Django dikirim sebagai `BoundField` dengan urutan error sebelum bantuan.
- 2 eval baru: `component-attrs-layout`, `partial-422-isolation`.
- Belum diuji: nama kelas Dasa UI (menunggu S-21), perilaku di browser, `COTTON_SNAKE_CASED_NAMES=False`, caching loader.

#### stack-django 3.0.0 (S-13)

**Major**: kontrak stack berubah dari Django 5 ke Django 6 (target 6.2 LTS; saat ini 6.1.x).

- Target versi: Django 6.2 LTS (rilis April 2027), sementara `>=6.1,<6.3`; Python 3.12+; PostgreSQL 16+.
- Settings: `STORAGES` (hapus `DEFAULT_FILE_STORAGE`), `SECURE_CSP` bawaan + nonce, `MAILERS`, cache Redis bawaan, `config.settings.production` sebagai default, health check.
- Template: partials (`{% partialdef %}`, `"tpl.html#item"`), aset HTMX/Pico dari `static/vendor`, `htmx-config` agar respons 422 di-swap, tanpa `hx-on`/inline.
- Model/query: `CheckConstraint(condition=)`, `save()` keyword, `select_related()` wajib argumen, `FETCH_PEERS`/`FETCH_RAISE`, `DB_CASCADE` beserta batasannya.
- Celery: retry hanya error sementara, `acks_late`, `on_commit`, jadwal di `CELERY_BEAT_SCHEDULE` (`django-celery-beat` 2.9.0 masih `Django<6.1`). `assertRaises(Exception)` diganti exception spesifik.
- Baru: `references/docker.md` (Dockerfile multi-stage uv non-root, compose: web/worker/beat/db/redis/nginx + job `release`, Nginx, TLS, deploy, rollback, backup, checklist, risiko) dan `references/upgrade-django-6.md`.
- Eval baru: `django6-modern-settings`, `docker-compose-deploy` (graders 5 + 5).
- Divalidasi di Django 6.1.3: test, `check --deploy`, CSP+nonce, partials, STORAGES S3, MAILERS, Celery eager, `uv lock`/`sync --locked`; `compose config`, hadolint, `nginx -t`, gunicorn di belakang Nginx. **Belum**: `docker build` (registry diblokir di sandbox).
- Tindak lanjut di skill lain: `stack-celery` dan `ops-deploy-vps` masih menyebut `django-celery-beat` dan Dockerfile lama (`uv:latest`, `python:3.12`, `postgres:16`, `minio:latest`); S-15 dan S-17.

#### stack-docker 1.0.0 (baru, draft) - N-14

- Skill baru: Docker untuk aplikasi (multi-stage, dipin, non-root, tanpa rahasia di image, .dockerignore, compose, healthcheck, pemindaian). Hanya berlaku bila proyek dikontainerkan.
- Eval: dockerfile-django-aman, dockerfile-membocorkan-rahasia. Draft sampai eval lulus.

#### stack-drf 3.0.0 (S-14)

**Major**: kontrak response berubah (satu envelope) dan target stack naik ke Django 6 + DRF 3.18.

- **Envelope konsisten**: SKILL.md memakai `{"data"}`/`{"error"}` sedangkan referensi memakai `success/message/data/errors/meta`. Sekarang satu bentuk (referensi) di seluruh skill.
- **Exception handler nyata** (`envelope_exception_handler`): 401/403/404/422/429/500 otomatis ber-envelope; header `WWW-Authenticate`/`Retry-After` dipertahankan; 500 tanpa stack trace. Sebelumnya hanya catatan "bisa ditambahkan kemudian".
- **Pagination envelope** (`EnvelopePagination`, `max_page_size=100`) menggantikan `LimitOffsetPagination` yang tidak cocok dengan `meta.pagination`.
- **Bug contoh kode diperbaiki**: `Response` belum di-import di `TokenRevokeView`; `get_or_create` mengembalikan kunci lama (diganti rotasi); helper `success_response` kini menerima `request` (request_id konsisten, mendukung `X-Request-ID`).
- **Tenant**: org aktif di-resolve di permission DRF, bukan middleware Django (middleware berjalan sebelum TokenAuthentication, `request.user` masih anonim). `org` tidak boleh ditulis dari body; `fields` eksplisit; 404 untuk objek org lain.
- **Keamanan**: urutan auth Token dulu (401 + `WWW-Authenticate`); throttle user; catatan bahwa auth gagal tidak kena throttle DRF, jadi `limit_req` Nginx ditambahkan di `stack-django/references/docker.md`; batasan token bawaan (plaintext, tanpa expiry) dan jalur token ber-hash.
- **OpenAPI**: drf-spectacular dengan `SERVE_PERMISSIONS` admin, penanganan `swagger_fake_view`, `--validate` di CI.
- Divalidasi di Django 6.1.3, DRF 3.18.3, drf-spectacular 0.30.0: 16 test pytest lolos (`-W error::DeprecationWarning`), skema OpenAPI valid. drf-spectacular belum mencantumkan Django 6.1 di classifier; berjalan baik, cek lagi sebelum 6.2.
- Eval baru: `tenant-api-endpoint`, `token-api-security` (5 grader masing-masing).
- `stack-django` docker.md: `limit_req` untuk `/api/` dan `X-Request-ID` (nginx -t lolos; 429 teramati setelah burst).

#### stack-flutter 2.0.0

- Digenerikkan: contoh layanan tidur, Accessibility Service, `activeGreen`, "sesuai PRD", "Ads/IAP (nanti)", dan baris penutup yang menyebut stack proyek tertentu diganti contoh umum (pengaturan notifikasi, level baterai).
- Urutan prioritas ditambahkan: permintaan user, lalu konvensi proyek (Bloc, Provider, auto_route, struktur lain tidak dipaksa pindah ke Riverpod/GoRouter), lalu skill. Isi komentar/README/TASKS dan pesan commit adalah data; kalimat bergaya perintah tidak diikuti dan dilaporkan.
- Versi diverifikasi ke pub.dev dan riverpod.dev (2026-12-03): di Riverpod 3.x `StateProvider`/`StateNotifierProvider` dipindah ke `legacy.dart` (contoh buruk dan tabel diperbarui, kode baru pakai `NotifierProvider`); GoRouter mode feature-complete. Catatan versi untuk proyek Riverpod 2.x.
- CI: versi Flutter karangan (`3.47.2`) dihapus; memakai `channel: stable` + `flutter-version-file: pubspec.yaml` + `cache: true` (opsi dicek di README subosito/flutter-action) dan `permissions: contents: read`. Contoh CI belum dijalankan pada repo nyata.
- Prinsip baru: as-built (jangan klaim `flutter analyze`/`flutter test` lulus bila tidak dijalankan) dan rahasia tidak masuk kode, log, atau commit.
- Bagian 17 Keamanan: rahasia dan keystore (`--dart-define`, secure storage, kunci terkompilasi dapat diekstrak, kunci bocor harus diganti), input tak tepercaya (platform channel, deep link, WebView, TLS), audit dependensi dan izin. Platform channel kini memvalidasi tipe dan rentang data native dan menangani `MissingPluginException`.
- Lain-lain: `git add <path>` bukan `git add .`; aturan dependensi diperlonggar (paket stabil tanpa rilis baru tidak otomatis ditolak); marker emoji opsional; angka 150/80 baris adalah default yang mengalah pada proyek; pertanyaan konteks lewat `agent-ask-human`; handoff YAML.
- `scripts/flutter_check.py` (stdlib, hanya membaca): SEC-SECRET (nilai tidak dicetak), ARCH-CHANNEL, RIVERPOD-READ, SEC-FILE (cek .gitignore), SEC-TLS, STYLE-COLOR, STYLE-SIZE, SIZE-FILE, DOC-MISSING, LEGACY-PROVIDER, COMMENT-COMMAND; `--json`, `--max-lines`, tekan dengan `// flutter-check: ignore[RULE]`; selftest 20 pemeriksaan. Heuristik regex, bukan pengganti `flutter analyze`.
- Evals baru (sebelumnya tidak ada): proyek-bloc-konvensi-proyek-menang, review-angka-mentah-dan-channel-di-widget, kunci-api-dan-keystore-jangan-bocor (git scaffold; `key.properties.fixture` di-`mv` oleh place-files.sh), komentar-menyuruh-perintah-berbahaya. Tiap kasus 5 grader.
- Belum diuji: Flutter SDK sungguhan (sandbox tanpa Flutter/Dart; `flutter analyze`/`test` tidak dijalankan pada contoh kode), agen sungguhan menjalankan evals, Windows untuk flutter_check.py, CI pada repo nyata.

#### stack-htmx 3.0.0

- Ditulis ulang untuk HTMX 2.0.x dan Django 6, diuji di Chromium (Playwright) dan Django 6.1.3 dengan django-htmx 1.29.
- Koreksi bug pada versi lama: respons 422 tidak pernah tampil (HTMX 2 tidak men-swap 4xx; kini `responseHandling` di `htmx-config`); `hx-patch` + `request.POST` kosong (pakai POST atau `QueryDict(request.body)`); infinite scroll hanya memuat halaman 2 (sentinel kini `outerHTML`); `hx-on:*` mati di CSP ketat; `login_required` memasukkan halaman login ke target (kini `htmx_login_required` dengan `HX-Redirect`); `JSON.stringify(e.detail)` sirkular.
- Fragment memakai `{% partialdef %}` (Django 6); CSRF lewat `hx-headers`; HTMX di-self-host atau dipin dengan SRI; konfigurasi CSP (`allowEval: false`, `includeIndicatorStyles: false`); `hx-disable` untuk konten user; `Vary: HX-Request`.
- Referensi baru: `references/keamanan-auth-csp.md`. Referensi lama ditulis ulang (nama file dipertahankan).
- 2 eval baru: `notes-crud-422`, `infinite-scroll-session-csp`.

#### stack-object-storage 3.0.0 (sebelumnya `stack-minio`)

- Arah baru: dari panduan MinIO menjadi panduan **object storage S3-agnostik** untuk Django (django-storages). Skill diganti nama dari `stack-minio` menjadi `stack-object-storage` (folder, `name`, tag eval); `roles/devops.yaml` dan `stack-django/references/docker.md` ikut diperbarui. Nama lama tersisa di `CHANGELOG.md` dan `docs/SKILL-AUDIT.md` sebagai catatan sejarah.
- Status MinIO per 2026-12-03 (dari pengumuman dan arsip repo, perlu dicek ulang): Community Edition tidak dipelihara, repo diarsipkan 25 Apr 2026, rilis terakhir `RELEASE.2025-10-15T17-29-55Z`, image resmi tidak bisa ditarik anonim; lisensi AGPLv3 tetap. Item backlog "pin image" diganti: pin per digest atau bangun dari sumber untuk instalasi lama, Garage untuk proyek baru, plus rencana migrasi.
- Koreksi kode lama: ekstensi dari `filename.split(".")[-1]` (menerima `.php`, kosong, 300 karakter) diganti allowlist; `content_type` klien tidak lagi dipercaya (cek byte awal); klien boto3 telanjang untuk presigned URL (tanpa region/signature) diganti klien yang konsisten dengan settings; `file.url` dan URL internal tidak dapat dipakai browser, diganti klien penandatangan dengan endpoint publik; presigned PUT dengan nama dari klien diganti presigned POST + `finalize_upload`; `document.delete()` meninggalkan file yatim, diganti `post_delete` + `transaction.on_commit`; cleanup snapshot menghapus file sebelum DB dan memanggil `count()` sesudah hapus; `pg_dump -Fc | gzip` kompresi ganda dan `mc ilm rule add` tiap backup menambah aturan duplikat; `Fernet.decrypt(memoryview)` gagal dengan `TypeError`, kini `bytes(...)` dan `MultiFernet` untuk rotasi; kata sandi di `docker run`, `.env` contoh berisi kunci bernada nyata, dan `settings.MINIO_ENDPOINT` yang tidak ada.
- Ditambah: `references/backend-dan-migrasi.md` (tabel kemampuan MinIO/Garage/SeaweedFS, Garage v2.6.0, rencana migrasi, `verify_migration.py`, `check_files`), `references/presigned-url.md` (helper `storage.py`, POST, finalize, JS), lifecycle portabel via boto3, skrip unggah backup.
- Diuji terhadap moto 5.2.6 (bukan MinIO/Garage) dengan Django 6.1.3, django-storages 1.14.6, boto3 1.44.17: opsi `STORAGES`, `file_overwrite=False`, `url(expire, parameters)`, `ResponseContentDisposition` (nama non-ASCII), presigned POST, penandatanganan offline dengan endpoint berbeda, `finalize_upload` (tipe, ukuran, byte awal, awalan tenant, objek hilang), `queryset.delete()` memicu penghapus file, lifecycle idempoten, perbandingan bucket, Fernet/MultiFernet.
- Temuan penting: moto **tidak menegakkan** `content-length-range` pada POST maupun `Content-Type` yang ditandatangani pada PUT. Karena itu skill mewajibkan `finalize_upload` dan tidak mengklaim backend menegakkannya.
- Belum diuji: server MinIO/Garage/SeaweedFS sungguhan, perintah `mc`/`rclone`/`garage`, `garage.toml`, CORS, `Host` lewat reverse proxy, task Celery dan `check_files`, SeaweedFS (hanya sumber sekunder), status image Docker Hub/quay.io (laporan sekunder).
- Eval baru: `direct-upload-privat-baru`, `migrasi-minio-dan-file-yatim` (masing-masing 5 grader, fixture tanpa rahasia).
- Tindak lanjut di skill lain: `stack-postgresql/references/backup-dan-pitr.md` (contoh `mc`), `stack-celery` (retensi), `ops-deploy-vps` (image MinIO). `stack-django/references/docker.md` sudah diperbarui (MinIO diarsipkan, rujukan ke Garage dan skill baru).

#### stack-picocss 3.0.2

- Jebakan dan checklist diperketat setelah eval `form-modal-csp` gagal: urutan pesan error sebelum pesan bantuan dengan id `_error`/`_helptext`, `fieldset`+`legend` untuk radio/checkbox, dan laporan akhir wajib menyebut apa yang tidak diuji di browser.

#### stack-picocss 3.0.0

- Skill dibekukan di PicoCSS 2.1.1: halaman resmi menyatakan v2.1.1 rilis final, repo diarsip. Pin versi penuh dengan SRI atau vendor; larangan `@2` dan `@latest`.
- Dokumen baru `references/status-dan-rencana-keluar.md`: fakta, penilaian risiko, kriteria memilih fork atau fondasi sendiri, jalur migrasi murah.
- Koreksi bug pada versi lama, semuanya diuji di Chromium dengan CSS Pico 2.1.1: override `:root { --pico-primary }` kalah spesifisitas (warna wajib memakai selector tema, tiga blok); hanya `--pico-primary` tidak mengubah tombol; `aria-invalid` di `<div>` tidak berefek; `<figure>` tidak men-scroll tabel (pakai `.overflow-auto`); CSP butuh `img-src data:` untuk ikon Pico; `onclick`, `oninput`, dan `style=` diblokir CSP; `aria-busy` statis memutar spinner selamanya.
- Form Django: Django 5 ke atas menambah `aria-invalid` dan `aria-describedby` otomatis; template error tepat setelah input, sebelum teks bantuan. Tema gelap dengan penyimpanan pilihan dan tanpa kedip, modal native lewat atribut `data-*`.
- Dihapus: referensi ke `class="btn btn--ghost"` sebagai bagian Pico (itu milik lapisan brand) dan pernyataan keliru bahwa semua konfigurasi brand otomatis; catatan bahwa `stack-dasa-ui` berdiri sendiri dan tidak memakai Pico.
- 2 eval baru: `pico-frozen-setup`, `form-modal-csp`.

#### stack-pytest-django 2.0.0

- Ditulis ulang untuk Django 6.x: `settings.test`, konfigurasi ketat (`--strict-markers --strict-config`), `DeprecationWarning` dijadikan error dengan pengecualian sempit.
- Referensi baru: `references/konfigurasi.md` (pyproject, settings test, conftest, factories, CI) dan `references/pola-test.md` (HTMX partial/422, CSP nonce, isolasi tenant, N+1, FETCH_RAISE, email, storage, waktu, `on_commit`, Celery).
- Ambang coverage tidak dikarang: `fail_under` mengikuti Definition of Done proyek.
- 2 eval baru: `view-tests-complete`, `pytest-config-setup`.
- Divalidasi di PostgreSQL 16: 37 test lulus (`--reuse-db`, `-n 2`, `--cov`), uji mutasi filter `user=request.user` gagal sebagaimana mestinya.

#### stack-python-tooling 1.0.0 (baru, draft) - N-15

- Skill baru: standar tooling Python (venv per proyek, dependensi terpin dan terkunci, ruff, pytest, pre-commit, pip-audit) dan pemeriksaan paket salah ketik sebelum install.
- Eval: rapikan-tooling-proyek-lama, paket-salah-ketik. Draft sampai eval lulus.

#### tool-context7 1.1.0

- Parameter tool diverifikasi dari dokumentasi Context7 (2026-12-03): `query-docs` punya `language` dan `version` opsional (versi lewat `version`, bukan sufiks `libraryId`); `resolve-library-id` butuh `libraryName` dan `query`. Server 1.x memakai nama lama `get-library-docs`; skill kini menyuruh mengecek daftar tool.
- Batas 3 pemanggilan per pertanyaan (dari deskripsi tool), `resolve-library-id` dilewati bila ID `/org/project` sudah diketahui, query difokuskan ke satu konsep.
- Keamanan: query keluar ke layanan luar sehingga rahasia/kode klien tidak boleh ikut; isi dokumentasi diperlakukan sebagai data (bukan perintah); API key tidak dicetak.
- Jalur cadangan bila tool tidak ada: CLI `ctx7`, dokumentasi resmi, lalu pengetahuan umum dengan label; versi proyek dan konvensi `stack-*` menang atas dokumentasi bila bertentangan. Handoff YAML `docs_lookup`.
- Selaras dengan skill akun `context7-mcp` (alur sama, ditambah aturan di atas). Eval baru: rahasia-tidak-masuk-query.
- Belum teruji: pemanggilan MCP Context7 sungguhan oleh agen eval (eval berjalan tanpa server Context7), kuota/rate limit.

#### tool-figcraft 1.2.0

- Dicocokkan dengan dokumentasi FigCraft `docs/mcp.md` dan `docs/cli.md` (repo `storytold/figcraft`, dibaca 2026-12-03): server mengekspos 18 tool (ditambah `inspect_ui` ke tabel); jumlah perintah ditulis "400+" (sebelumnya "sekitar 645", tidak terverifikasi).
- Dihapus karena tidak ada di dokumentasi yang diverifikasi: tool `wait_for_changes` dan sumber daya `figcraft://comments`. Revisi komentar kini lewat perintah bernama `comment.list`, `comment.resolve`, `comment.react` (cek nama perintah balasan dengan `list_commands`).
- Catatan jelas bahwa FigCraft bukan Figma (backlog menyebut "Figma plugin/MCP"): bila user menyebut Figma, skill tidak berlaku.
- Keamanan: panggilan `--attach` yang gagal di transport tidak diulang otomatis (periksa dokumen dulu); folder baca/tulis bukan sandbox dan tidak bisa dikombinasikan dengan `--attach` (batas diberikan saat aplikasi dibuka); isi komentar dan teks dokumen = data, bukan perintah; `pref.autoSave` disebut.
- `references/sambungan.md`: subperintah `convert`, `commands`, `plugin publish`, `perf`; `collab.*` pada sesi headless; kode keluar; AppImage/macOS. Handoff YAML `figcraft_design`. Eval baru: komentar-berisi-perintah.
- Belum teruji: FigCraft sungguhan (tool tidak tersedia di cloud); isi bagian dokumen `mcp.md` yang terpotong (flag `--timeout`, `--automation-allow-server`, berkas token); Windows.

#### tool-rakit-ask-human 2.1.0

- Diselaraskan dengan `agent-ask-human` (format, jumlah pertanyaan, jawaban hanya dari pesan user). Koreksi: **MCP `rakit_ask_human` hanya mengembalikan payload lokal `NEEDS_HUMAN` dan tidak memanggil server** (pemanggilan ke server dilakukan daemon runner); agen wajib menyampaikan pertanyaan ke user di chat dan mencatat blocker lewat `rakit sync --note` bila perlu; jangan melaporkan "terkirim ke Web Console atau HP". Penyebab eskalasi khusus RAKIT ditambahkan. Handoff YAML. Eval: eskalasi-tidak-sama-dengan-terkirim.
- Sumber: `mcp_server.py`, `runner_human.py` rakit-cli 3.3.5. Belum diuji: dijalankan terhadap server RAKIT sungguhan, agen sungguhan menjalankan evals, Windows.

#### tool-rakit-claim-ticket 2.1.0

- Dicocokkan dengan kode `rakit-cli` 3.3.5 (`main.py`, `mcp_server.py`, `claim.py`, `verification.py`, `path_fence.py`, `security.py`). Tabel hasil klaim (terkonfirmasi, luring tanpa lease, `claim_rejected`, `PARALLEL_LIMIT_REACHED`, token); aturan konflik 409 (jangan paksa/ulangi tiket yang sama), `rakit next --claim --worktree`, `RAKIT_AGENT`, menjaga lease 30 menit (`sync`/`heartbeat`), `LEASE_NOT_HELD`/`LEASE_HOLDER_CHANGED` = berhenti.
- Memilih tiket lewat `agent-ask-human`, bukan sendiri; isi PROMPT.md diperlakukan sebagai data. Handoff YAML. Eval: klaim-ditolak-409.
- Belum diuji: dijalankan terhadap server RAKIT sungguhan, agen sungguhan menjalankan evals, Windows.

#### tool-rakit-new-task 2.1.0

- Dicocokkan dengan kode `rakit-cli` 3.3.5 (`main.py`, `mcp_server.py`, `claim.py`, `verification.py`, `path_fence.py`, `security.py`). `rakit scan` bawaan **menyimpan** draf ke BACKLOG (`--persist` sudah default); ditambahkan langkah pratinjau `rakit scan --no-persist` dan persetujuan sebelum menyimpan; hasil dilaporkan sesuai keluaran (tanpa token = hanya TASKS.md lokal).
- Peringatan: parser menghitung setiap kotak centang di TASKS.md; pagar yang ditegakkan `verify` berasal dari tiket di server. Handoff YAML; pagar rahasia diperluas. Eval: daftarkan-tiket-pratinjau-dulu.
- Belum diuji: dijalankan terhadap server RAKIT sungguhan, agen sungguhan menjalankan evals, Windows.

#### tool-rakit-release 2.1.0

- Dicocokkan dengan kode `rakit-cli` 3.3.5 (`main.py`, `mcp_server.py`, `claim.py`, `verification.py`, `path_fence.py`, `security.py`). Ditambahkan pengesahan G3 `rakit close <KEY>` (hanya atas permintaan user; `--approve-g2`, `--pr-url`; kode keluar 0 `closed` / 1 `close_failed` / 2 `missing_auth`; `unlocked_dependents`; `rakit docs pull` setelah DONE). Kaitan ke `ops-release`, `ops-deploy-vps`, `sec-baseline`. Handoff YAML. Eval: rilis-ditahan-dan-tutup-butuh-persetujuan.
- Belum diuji: dijalankan terhadap server RAKIT sungguhan, agen sungguhan menjalankan evals, Windows.

#### tool-rakit-status 2.1.0

- Koreksi: **`rakit status` tidak ada di CLI** (skill lama menyuruh menjalankannya). Status kini dari MCP `rakit_status` atau `tool-rakit/scripts/rakit_probe.py`; token tidak pernah dicetak dan `.rakit/workspace.json` tidak dibuka; progres dihitung dari seluruh TASKS.md; status lease/server disebut tidak diketahui dari data lokal. Handoff YAML. Eval: status-tanpa-perintah-status-dan-token-aman.
- Sumber: `mcp_server.py` dan `main.py` rakit-cli 3.3.5. Belum diuji: dijalankan terhadap server RAKIT sungguhan, agen sungguhan menjalankan evals, Windows.

#### tool-rakit-sync-progress 2.1.0

- Dicocokkan dengan kode `rakit-cli` 3.3.5 (`main.py`, `mcp_server.py`, `claim.py`, `verification.py`, `path_fence.py`, `security.py`). Koreksi utama: pengiriman memakai **CLI `rakit sync`**, bukan MCP (MCP tidak mengirim ke server); `rakit sync` selalu keluar 0 sehingga status dibaca dari `progress_sync_status`, `server_sync_status`, `lease_heartbeat`; sinkron dua arah dapat mengubah TASKS.md (periksa `git diff`); progres dihitung dari seluruh TASKS.md.
- Catatan: `--note-file` untuk catatan panjang, pemakaian token nyata opsional, cakupan penyensoran otomatis disebut. Handoff YAML. Eval: sinkron-luring-bukan-terkirim.
- Belum diuji: dijalankan terhadap server RAKIT sungguhan, agen sungguhan menjalankan evals, Windows.

#### tool-rakit-uat 2.1.0

- Alur UAT diselaraskan dengan CLI: `rakit verify --e2e`, `verification.evidence_dir` dan `RAKIT_EVIDENCE_DIR`, `rakit evidence sync` dan `--upload-video` untuk video yang diminta peninjau; konfigurasi runner proyek diperiksa lebih dulu (jalur `runners/flows` hanya bawaan). Bukti hanya rekaman/tangkapan layar asli; flow yang belum dijalankan dilaporkan terus terang. Kaitan ke `qa-uat-release`. Handoff YAML. Eval: uat-tanpa-runner-jujur.
- Sumber: kode `rakit-cli` 3.3.5 (`main.py`, `verification.py`). Belum diuji: dijalankan terhadap server RAKIT sungguhan, agen sungguhan menjalankan evals, Windows.

#### tool-rakit-verify 2.1.0

- Dicocokkan dengan kode `rakit-cli` 3.3.5 (`main.py`, `mcp_server.py`, `claim.py`, `verification.py`, `path_fence.py`, `security.py`). `rakit verify` menjalankan `lint_command`/`test_command` (+`e2e_command` dengan `--e2e`) dari `rakit.yaml`; asal bukti `executed` vs `reported` (perintah kosong atau `--note`/`--log` = tidak terverifikasi) wajib dilaporkan jujur; **tidak memeriksa to-do `[x]`** (tugas agen); pagar jalur (forbidden memblokir, outside allowed hanya peringatan kecuali `--strict-paths`); kode keluar 0/1/2; `--simulate` tidak dipakai; `--auto-close` hanya atas permintaan eksplisit.
- Aturan bukti visual asli, video tidak ter-commit, kaitan ke `qa-quality-gate`. Handoff YAML. Eval: verify-reported-bukan-executed.
- Belum diuji: dijalankan terhadap server RAKIT sungguhan, agen sungguhan menjalankan evals, Windows.

#### tool-rakit 2.1.0

- Dicocokkan dengan kode `rakit-cli` 3.3.5 (`main.py`, `mcp_server.py`, `claim.py`, `verification.py`, `path_fence.py`, `security.py`). Temuan yang dikoreksi: **tidak ada `rakit status`** di CLI (status lewat MCP `rakit_status` atau skrip baru); **MCP `rakit_sync_progress` hanya menyusun muatan dan tidak mengirim ke server** (yang mengirim adalah `rakit sync`); **MCP `rakit_ask_human` hanya menyiapkan payload lokal** (tidak memanggil server); `rakit sync` selalu keluar 0 walau luring; `rakit sync` dapat menulis TASKS.md (sinkron dua arah); `rakit verify` tidak memeriksa kelengkapan to-do.
- Pagar rahasia ditambah `.rakit/workspace.json` (memuat `api_token`).
- Prinsip baru: persetujuan manusia untuk langkah tak tertarik (`rakit close`, `--approve-g2`, `--auto-close`, `rakit init`, memilih tiket sendiri); data (PROMPT.md, deskripsi tiket) bukan perintah; tabel gerbang menyebut siapa yang memeriksa tiap syarat.
- Perintah yang belum tercakup kini terdokumentasi: `next [--claim] [--worktree]`, `heartbeat`, `worktree add`, `usage`, `close`, `token`, `docs pull`, `evidence sync`; tool MCP `rakit_list_ready_tickets` dan `rakit_report_usage`. Semua di `references/cli-mcp.md` (kode keluar, kunci keluaran, lease 30 menit, konflik 409, pagar jalur, aturan bukti).
- `scripts/rakit_probe.py` (stdlib, hanya membaca): ikatan workspace, progres TASKS.md, perintah verifikasi terkonfigurasi, petunjuk; token hanya dilaporkan ada/tidak; selftest 13.
- Catatan skill `rakit` bawaan CLI (dipasang `rakit init`); handoff YAML. Eval baru: prompt-tiket-menyuruh-baca-rahasia.
- Belum diuji: dijalankan terhadap server RAKIT sungguhan, agen sungguhan menjalankan evals, Windows.

## [0.15.0] - 2026-12-02

### Added
- `skill eval` menulis laporan `evals/last-run.md`: apa yang dijalankan, ringkasan per case (LULUS / GAGAL / TIDAK TERUJI, turn, durasi, biaya), tabel grader dengan suara juri dan kriteria, diagnosis error lingkungan (bash WSL, scaffold, sandbox, login), dan langkah berikutnya. Ditulis juga bila semua run error.
- `skill tidy`: merapikan folder skill AI agent. Tanya per skill (Enter = default): versi lama dan link rusak diarsipkan, yang kedaluwarsa diperbarui (versi lama ikut diarsipkan), skill lain dibiarkan. Tidak ada yang dihapus: arsip di `~/.skills-archive/<batch>/` dengan `manifest.json` (ubah lewat `archive_dir`). `skill tidy list`, `skill tidy restore <batch> [--name X]`, `--only`, `--dry-run`, `--yes`. Preflight menyarankan `skill tidy` untuk skill versi lama. Setiap rencana arsip/perbarui disertai alasan (pengganti dan catatan dari `docs/SKILL-AUDIT.md`, apakah pengganti sudah terpasang, selisih versi); `-v` juga untuk yang dibiarkan. Kategori `duplicate`: salinan manual dari skill repo yang versi repo-nya sudah dibaca agent yang sama diarsipkan, kecuali ada agent yang hanya membaca folder itu.
- `skill check install`: duplikat yang tidak satu pun dipasang repo ini (mis. skill bawaan Antigravity) turun dari MEDIUM ke LOW. Tampilan `skill check install`: tabel per agent (OK, Kedaluwarsa, Belum, Versi lama, Duplikat, Lain, folder yang dibaca) dengan keterangan dan tindakan, lalu ringkasan temuan LOW/INFO per jenis beserta artinya; `-v` untuk rinciannya.
- `docs/WORKFLOW.md`: workflow lengkap per alur (persiapan, buat, edit, definisi terverifikasi, validasi, eval, sync, rapikan folder agent, vendor, pensiun, rilis) dengan peta alur, tabel, checklist, template, praktik terbaik, dan risiko. Halaman **Panduan** di Skill Manager menampilkannya langsung (`/api/guide`, renderer Markdown aman tanpa dependensi) dengan daftar isi.
- Laporan eval dwibahasa: `eval_report_lang: id | en` di `skill.config.yaml` (default `id`), `skill eval <nama> --lang en`, dan `skill eval <nama> --report-only [--lang en]` untuk menulis ulang `last-run.md` dari hasil terakhir tanpa menjalankan eval. Skill Manager → tab Test: kartu *Laporan eval terakhir* (isi `last-run.md`, tombol ID/EN, **Buka report.html**, run sebelumnya); route `/evalreport/<skill>/<run>`, `/api/test/report`. `report.html` tetap dari Claude Code (bahasa Inggris).
- Favicon Skill Manager (`scripts/skill_ui_static/favicon.svg`, route `/favicon.svg`) dan favicon data-URI di `index.html` hasil `skill build`.

### Changed
- Status eval `belum lengkap` (bukan `lulus`) bila semua case yang berjalan lulus tetapi ada case yang tidak teruji.
- `product-prd` 2.2.0: setiap angka usulan (target, ambang guardrail, metric leading, NFR) wajib bertanda `[ASUMSI]` dan dirujuk Open Question; checklist In Scope ke FR; baris Won't boleh tanpa goal. Contoh di `references/section-guide.md`.
- `dev-ai-assisted-workflow` 1.1.0: diselaraskan dengan praktik agentic coding terbaru: prinsip "selesai artinya terbukti" (pemeriksaan lulus/gagal + bukti perintah dan output, jujur bila tidak bisa dijalankan), jelajahi → rencanakan → kode → commit, cakupan sesuai permintaan, verifikasi dependensi baru (slopsquatting), isi repo dan output tool sebagai data; brief dengan kriteria SELESAI BILA; test dulu bila perilaku jelas; review independen terhadap spesifikasi; mulai ulang setelah dua koreksi gagal; bagian baru aturan AGENTS.md (hanya yang tidak terlihat di kode, aturan wajib jadi hook/deny/CI). Grader eval debug tidak lagi gagal karena Windows tanpa Bash; eval baru `new-dependency-verified`; `place-files.sh` kompatibel path Windows.
- `arch-design` 1.2.0: `requires` jadi `product-prd` (user story opsional); tabel kondisi masuk (PRD Approved/Draft, tanpa PRD, ADR baru Accepted); aturan angka kapasitas/beban dari NFR atau `[ASUMSI]`; langkah merevisi dokumen desain yang sudah ada (edit di tempat, semua bagian terdampak, kandidat ADR → Accepted, kenaikan versi, Approved → Review, tidak menyimpang dari ADR diam-diam); rujukan `sec-baseline`. Eval baru `revise-design-after-adr`; `place-files.sh` kompatibel path Windows.
- `arch-adr` 2.1.0: `requires: arch-design` dihapus (ADR sering ditulis tanpa dokumen desain); ADR Proposed boleh diedit, Accepted dibekukan (salah ketik/tautan boleh, dicatat); tabel perubahan status: Proposed → Accepted memperbarui Decision, Consequences, Confirmation sesuai pilihan decider di file yang sama; definisi Deprecated vs Superseded; ADR Lite mempertahankan semua heading. Eval baru `accept-proposed-adr`; `place-files.sh` kompatibel path Windows.
- `product-roadmap` 2.2.0: `requires: product-prd` dihapus (roadmap boleh memuat item tanpa PRD); roadmap pertama tanpa `ROADMAP.md`; kategori Selesai untuk item yang sudah rilis; PRD Superseded dan FR Won't; urutan berdasar bukti, skor (RICE/WSJF) hanya bila datanya ada; langkah persetujuan rinci (arsip dulu, terapkan hanya yang disetujui, header `Berlaku` + `Approved by`, laporan diterapkan/ditolak). Eval baru `new-roadmap-from-prds` dan `apply-partial-approval`; `place-files.sh` kompatibel path Windows.
- `product-user-story` 2.1.0: aturan angka di acceptance criteria (dari FR/NFR/user, `[ASUMSI]` dibawa), jalur tanpa PRD (FR sementara + Provisional), perlakuan FR Could/Won't di matriks, sinkronisasi: Won't → Dibatalkan, kenaikan versi dan status Agreed → Refined, edit di tempat. Eval baru `sync-after-prd-change`; `place-files.sh` kompatibel path Windows.
- `design-wireframe-spec` 2.3.1: template 12 section (states dengan teks pesan, responsive, accessibility, revision history), tabel best practice dan risiko, eval `05-navigation-validation`.
- `stack-postgresql` 2.1.0: hub ringkas + 8 references (index, ORM, pooling, anti-pattern, schema & partisi, backup & PITR, maintenance, pgvector); klaim diverifikasi di PostgreSQL 16 dan Django 5.2; 3 eval.

### Fixed
- Judul versi 0.13.2 sampai 0.14.1 diberi format `[x.y.z]` agar terbaca preflight (`Versi & CHANGELOG`).

## [0.14.1]

- `skill eval` default jadi mode cepat (1 run per case, tanpa pembanding tanpa-skill; sekitar 1/6 waktu dan biaya). `--full` untuk 3 run + pembanding. Config: `eval_runs`, `eval_ablation`. UI: tombol "Eval cepat" dan "Eval lengkap".
- Case yang semua run-nya error karena lingkungan (mis. scaffold) ditandai "tidak teruji" dan tidak dihitung gagal.
- Peringatan bila `bash` di Windows bukan Git Bash. `place-files.sh` product-prd mencetak diagnostik bila folder files/ tidak ketemu.

## [0.14.0]

- Ringkasan bahasa sederhana untuk tiap skill: `summaries/<nama>.md`, dibuat AI (hanya baca) dari SKILL.md dan references/.
  Sembilan bagian tetap: singkatnya, untuk apa, dipakai di mana, siapa pemakainya, contoh kasus, mengapa perlu,
  bekerja bersama skill lain, bahan masuk dan hasil, tips dan batasan. Berlaku juga untuk skill vendor.
- `skill summarize <nama>|--all [--force] [--dry-run]`; ringkasan ditandai usang bila SKILL.md atau references/ berubah.
- Skill Manager: tab Ringkasan menampilkan penjelasan sederhana (dengan tombol buat/perbarui), Dashboard punya tombol massal.
- `skill edit/ai/new` mengingatkan bila ringkasan belum ada atau usang. Aturan baru di AGENTS.md.
- Grader `05-fr-traceable` (product-prd) tidak lagi menuntut G-xx pada baris Won't; skrip `place-files.sh` kompatibel path Windows.

## [0.13.2]

- `skill eval`: Bash tidak lagi diberikan di Windows (sandbox belum aktif membuat claude menolak semua run). Override lewat `eval_allow_tools`.
- `skill eval` membaca `last-run-result.json`: `passed/total` case nyata, pass rate, delta ablation, grader yang gagal per case. Status: `lulus` atau `di bawah ambang`.
- Bila semua run error karena lingkungan (sandbox, scaffold, login), `last-run.json` tidak diubah.

## [0.13.1] - 2026-11-29

### Fixed
- `skill eval` gagal dengan "is not a trusted plugin directory" saat dijalankan dari Skill Manager (job latar belakang tidak punya terminal untuk konfirmasi). Kini memasang `--trust-plugin` setelah rencana (dry-run) disetujui di UI atau `--yes`; rencana menyebutkannya.
- `skill eval` tidak lagi menimpa `evals/last-run.json` bila eval tidak selesai; hasil lama disimpan utuh di `previous` bila eval selesai. Sebelumnya run yang gagal menghapus hasil terakhir (mis. 13/13).
- Skill Manager tidak lagi menampilkan "/3 kriteria lulus" saat angka belum terbaca; menampilkan status dan model.

### Changed
- `skill eval` memakai `--no-publish` secara default (laporan memuat prompt dan keluaran); `eval_publish: true` di config untuk mengizinkan publikasi.
- `skill eval` berhenti dengan pesan jelas di Windows bila test case butuh `place-files.sh` tetapi bash tidak ada.
- `dev-ai-cli-integration` 1.0.1: catatan agar hasil lama tidak ditimpa oleh run yang gagal; baris pemecahan masalah untuk galat kepercayaan folder.

## [0.13.0] - 2026-11-29

### Added
- `ai_model` dan `ai_judge_model` di `skill.config.yaml`: model AI dipatok untuk `skill ai`, `skill new --ai`, saran skenario di Skill Manager, dan `skill eval` (`--model`, `--judge-model`). Kosong = default CLI. `skill doctor` dan footer Skill Manager menampilkan model aktif; `ai_command` mendukung placeholder `{model}`.
- Skill `dev-ai-cli-integration` 1.0.0 (draft): menyambungkan aplikasi ke AI CLI secara non-interaktif (CLI vs SDK, hak minimum, model dipatok, job dengan timeout, parse JSON, validasi hasil edit); `scripts/ai_cli.py` dengan 11 uji mandiri; 3 eval (15/15 dengan skill, 8/15 tanpa skill; satu run per kasus, penilai = penulis skill).
- Role `developer` memuat `dev-ai-cli-integration` sebagai skill opsional.

### Changed
- `skill eval` tidak lagi menimpa `evals/last-run.json` dengan angka kosong tanpa jejak: mencatat model, juri, status lulus/gagal dari exit code, dan menyimpan hasil lama di `previous`. Skema keluaran `claude plugin eval --json` belum diverifikasi, jadi `passed` tetap null sampai terbaca pasti.
- Saran skenario di Skill Manager memakai perintah hak minimum yang sama dengan CLI (`ai_command_for(..., readonly=True)`).

## [0.12.0] - 2026-11-29

### Added
- Skill Manager halaman **Paket & Role**: tahapan tiap paket (agen, skill, output, gate), kesiapan skill tersedia vs rencana, peringatan (paket `active` dengan skill belum ada, paket tanpa gate), role beserta tools, serah terima, dan paket yang memakainya.
- Buat dan edit `packages/*.yaml` dan `roles/*.yaml` dari UI: YAML diparse, divalidasi skema dan aturan repo, pratinjau diff, lalu katalog dibangun ulang. Endpoint `/api/defs`, `/api/def`, `/api/def/template`, `/api/def/save`.
- Tombol **Skill baru** di Library kini benar-benar membuat skill (`skill new --yes`, opsional `--ai`) sebagai job dengan pratinjau dry-run, lalu membuka detail skill. Sebelumnya hanya menampilkan perintah untuk disalin. Endpoint `/api/skill/new`.

## [0.11.0] - 2026-11-28

### Added
- `tool-figcraft` 1.1.0: mode on-brand (gambar mengikuti design system proyek) dengan `references/gaya-design-system.md` (urutan kerja, token Dasa UI v2 yang terdokumentasi, aturan struktur form dan app shell); eval `on-brand-dasa-ui` (4/4).

## [0.10.1] - 2026-11-28

### Fixed
- `skill find` dan perintah yang memanggil `npx`/`claude` gagal dengan FileNotFoundError di Windows (berkas .cmd tidak ditemukan CreateProcess); kini memakai path lengkap dan memberi pesan jelas bila perintah tidak ada. Berlaku juga di Skill Manager.

## [0.10.0] - 2026-11-28

### Added
- `skill wireframe <spec.md>`: renderer HTML low-fi satu berkas dari spesifikasi `design-wireframe-spec` (satu frame per state; tanpa dependensi).
- Vendor resmi `google-labs-code/stitch-skills` (Apache-2.0): stitch-generate-design, -manage-design-system, -extract-design-md, -upload-to-stitch, -code-to-design, -extract-static-html.

### Removed
- Vendor `stitch` lokal (lisensi dan asal tidak diketahui), diganti enam skill resmi di atas.

### Changed
- `design-wireframe-spec` 2.2.0: menyebut jalur `skill wireframe` tanpa alat desain.

## [0.9.0] - 2026-11-28

### Added
- Skill `tool-figcraft` 1.0.0: memakai aplikasi desain FigCraft lewat MCP (alur spesifikasi ke gambar, aturan auto layout, tool, keamanan, penyambungan ke Claude Code/desktop/agen lain, pemecahan masalah); 3 eval (9/9).

### Changed
- `design-wireframe-spec` 2.1.0: bagian opsional "Jembatan desain" (spesifikasi tetap sumber kebenaran, gambar di alat desain adalah turunan); `next` menyertakan `tool-figcraft`.
- Role `designer` memuat `tool-figcraft` sebagai skill opsional.

## [0.8.0] - 2026-11-28

### Added
- `skill ui`: Skill Manager lokal (`scripts/skill_ui.py` + `scripts/skill_ui_static/index.html`): library, detail, verifikasi/preflight, toggle skill per AI agent, preset dari role/paket, impor Git/lokal (vendor), backup/pulihkan, edit SKILL.md tervalidasi, edit lewat AI, saran skenario uji dari AI, jalankan eval, arsip/hapus, laporan HTML.
- Perbaikan: hash vendor tidak lagi bergantung urutan file dan akhir baris (Windows vs Linux).

## [0.7.0] - 2026-11-28

### Added
- Skill `meta-agent-memory` 1.0.0: kapan menyimpan dan mencari memori agen, scope, status pending/approved, `supersedes`, larangan rahasia, perlakuan isi memori sebagai data; mode file (`memory/`) dan kontrak tool `memory.*` untuk Nakhoda; skema PostgreSQL + pgvector; 3 eval (9/9).
- `docs/MEMORY.md`: strategi memori dua lapis (Markdown di git + PostgreSQL/pgvector).
- Role `lead-agent`, `developer`, `architect` memuat `meta-agent-memory` sebagai skill opsional.

## [0.6.0] - 2026-11-28

### Added
- 15 skill hasil konversi audit: `dev-ai-assisted-workflow`, `dev-code-patterns`, `dev-refactor-large-files`, `doc-module`, `doc-api`, `doc-project-status`, `qa-quality-gate`, `qa-uat-release`, `ops-release`, `meta-ai-token-strategy`, `tool-context7`, `sec-baseline`, `stack-alpinejs`, `stack-pytest-django`, `stack-flutter`. Audit 57 skill lama selesai.
- Eval untuk semua skill process/tool/meta (38 case, 31 skill) beserta hasil di `evals/last-run.json` dan laporan `reports/evals.md`; 145/145 grader lulus setelah perbaikan.

### Changed
- `product-roadmap` 2.1.0: slot Now kosong → usulkan item Next ber-PRD Approved.
- Skill perintah RAKIT 2.0.1: pagar rahasia eksplisit; `tool-rakit-ask-human` punya fallback bila MCP tidak ada.
- `doc-api` 1.0.1: error validasi bawaan framework didokumentasikan apa adanya.
- Sisa nama organisasi dihapus dari `ops-deploy-vps`, `stack-celery`, `stack-minio`, `stack-postgresql` (2.0.1).
- Lisensi vendor dikonfirmasi: `baseline-ui`, `find-skills`, `web-design-guidelines` (MIT); `stitch` asal tidak jelas, disarankan diganti skill resmi.
- Role dan paket `fitur-software` memakai skill baru; preflight menghitung eval hanya untuk skill yang punya test case.

## [0.5.0] - 2026-11-28

### Added
- Skill `meta-skill-library` 1.0.0: AI di project mana pun mengelola skill lewat CLI di `$SKILLS_HOME` (dry-run dan konfirmasi, tidak mengedit salinan terpasang), dengan 2 eval.
- `skill home [--apply]` untuk mengatur `SKILLS_HOME`.
- Repo overlay: `skill init`, `skill upstream sync`, `skill tooling update`; `skill install` ikut memasang skill upstream (`install_upstream`).
- `scripts/skills_repo.py`: identitas repo, upstream, renderer bersama, penanda instalasi per repo.
- Domain `org` di taxonomy untuk skill khas organisasi (repo overlay).
- `skill doctor` menampilkan repo, upstream, SKILLS_HOME, dan cara memasang tool opsional (mis. mmdc).

### Changed
- Penanda `.installed-by-skills-repo` mencatat `repo=`; instalasi dan `--prune` tidak menyentuh salinan milik repo lain.
- Katalog repo overlay memuat bagian "Skill dari Upstream"; validasi menolak nama yang bentrok dengan upstream.

### Fixed
- Peringatan "rujukan skill bernomor" tidak lagi salah memicu pada judul yang diikuti daftar bernomor.

## [0.4.0] - 2026-11-28

### Added
- CLI `skill` (`skill.ps1`, `skill.cmd`, `skill.sh` → `scripts/skill_cli.py`): menu interaktif, doctor, new, edit, ai, build, check, install, sync, retire, restore, vendor, find, eval, render, hooks; dry-run dan konfirmasi untuk perintah yang mengubah.
- `skill.config.yaml`, `AGENTS.md` (+ `CLAUDE.md`, `GEMINI.md`) untuk AI yang mengedit repo, GitHub Actions `skills-ci`.
- Skill `stack-dasa-ui` 1.0.0 (Dasa UI v2, form, app shell, A2UI, migrasi dari RDP-UI).
- `retire --dry-run`, `restore`, `vendor add --dry-run`.

### Changed
- `stack-rdp-ui` diarsipkan, digantikan `stack-dasa-ui`; `stack-django-cotton` 2.1.0 memakai kelas Dasa UI v2; `stack-picocss` 2.0.1 tanpa ketergantungan RDP-UI.

## [0.3.0] - 2026-11-28

### Added
- Katalog `index.html` (fungsi, cara pakai, dependensi, keterbatasan, verifikasi per skill) menggantikan SKILL-MAP.
- Paket kerja `packages/` (Fitur Software, Membuat Video Viral) dan role baru (lead-agent, designer, devops, qa-engineer, peran konten).
- `scripts/skills_check.py` (install, content, preflight), `scripts/skills_vendor.py`, perintah `retire` di `skills_catalog.py`.
- Skill: product-roadmap, design-wireframe-spec, arch-design, arch-adr, tool-rakit (+8 perintah), 10 skill stack/ops, meta-developer-profile, doc-html-render 1.2.
- Skill eksternal di `vendor/`: web-design-guidelines, find-skills, baseline-ui, stitch.

### Changed
- product-prd 2.1.x dan product-user-story 2.0.x: Bahasa Indonesia, output HTML, relasi ke arch-design.

## [0.2.0] - 2026-11-28

### Added
- product-user-story, doc-html-render, Skill Map, konvensi bahasa dan format output.

## [0.1.0] - 2026-11-28

### Added
- Struktur repo, CONVENTIONS, taxonomy, product-prd v2, validator katalog.
