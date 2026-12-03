# Flag AI CLI yang Relevan

Diverifikasi dari `--help` asli pada **2026-12-03**: Claude Code 2.1.334, Codex CLI 0.173.0 (`codex exec`),
Gemini CLI 0.72.0, di Linux. Belum ada yang dijalankan dengan login (semua berhenti di galat autentikasi
atau jaringan), jadi yang terbukti hanyalah bahwa parser menerima flag-nya. Flag berubah antar versi:
jalankan `<cli> --help` di versi yang akan dipakai dan catat versinya di handoff (`verified_with`).

## Claude Code (`claude`)

| Kebutuhan | Flag | Catatan |
|---|---|---|
| Mode non-interaktif | `-p`, `--print` | Prompt sebagai argumen atau lewat stdin (bantuan menyebut "useful for pipes"; pembacaan stdin belum dibuktikan dengan login). Dialog kepercayaan folder dilewati di mode ini: jalankan hanya di folder tepercaya |
| Pilih model | `--model <model>` | Alias (`sonnet`, `opus`) ikut model terbaru; atau nama model lengkap |
| Model cadangan | `--fallback-model <model>` | Hanya mode print |
| Batasi tool | `--allowedTools <daftar>` | Tugas baca: `Read,Glob,Grep`. Pola `Bash(python scripts/*)` membatasi perintah |
| Larang tool | `--disallowedTools <daftar>` | Pagar tambahan |
| Mode izin | `--permission-mode <mode>` | Pilihan: `acceptEdits`, `auto`, `bypassPermissions`, `manual`, `dontAsk`, `plan`. Edit terkontrol: `acceptEdits`; hindari `bypassPermissions` <!-- skills-check: ignore[SEC-SAFETY-BYPASS] --> |
| Prompt izin di mode print | `--permission-prompts host\|none` | `none`: semua yang akan memunculkan prompt ditolak otomatis. Cocok untuk aplikasi tanpa orang yang menjawab |
| Format keluaran | `--output-format text\|json\|stream-json` | `json` = satu hasil; bentuk amplopnya dicek di mesin |
| Skema keluaran | `--json-schema <skema>` | Hanya mode print; tetap validasi |
| Batas biaya | `--max-budget-usd <angka>` | Hanya mode print |
| Tanpa jejak sesi | `--no-session-persistence` | Hanya mode print |
| Instruksi tambahan | `--append-system-prompt <teks>` | Menambah, bukan mengganti |

Teramati tanpa login: pesan `Authentication error`, kode keluar 1.

Menjalankan test case skill: `claude plugin eval <folder-skill>` dengan opsi `--model`, `--judge-model`
(default juri: haiku), `--runs <n>`, `--case <glob>`, `--tag`, `-j/--concurrency`, `--allow-tools`,
`--scaffold`, `--threshold`, `--max-cost-usd`, `--json [path]`, `--report <path>`, `--no-publish`. Tanpa
`--no-publish`, laporan dapat dipublikasikan ke claude.ai; tambahkan jika hasil tidak boleh keluar dari mesin.

## Codex CLI (`codex exec`)

| Kebutuhan | Flag | Catatan |
|---|---|---|
| Non-interaktif | `codex exec [PROMPT]` | Tanpa PROMPT atau dengan `-`, prompt dibaca dari stdin; bila stdin dialirkan dan PROMPT ada, stdin ditambahkan sebagai blok `<stdin>` |
| Pilih model | `-m`, `--model <model>` | |
| Hak | `-s`, `--sandbox read-only\|workspace-write\|danger-full-access` | Baca: `read-only`. Edit: `workspace-write`. Hindari `danger-full-access` dan `--dangerously-bypass-approvals-and-sandbox` |
| Tanpa jejak sesi | `--ephemeral` | |
| Keluaran | `--json` (JSONL peristiwa), `-o`/`--output-last-message <berkas>`, `--output-schema <berkas>` | `-o` memberi pesan akhir bersih tanpa memilah JSONL |
| Folder kerja | `-C`, `--cd <dir>`; `--skip-git-repo-check` | Pemeriksaan repo git adalah pengaman; jangan dimatikan tanpa alasan |
| Dihapus | `--full-auto` | Ditolak di 0.173.0: `error: unexpected argument '--full-auto'` |

Teramati: tanpa akses jaringan ke API, `codex exec` menggantung (coba ulang terus) sampai dibunuh; timeout wajib.

## Gemini CLI (`gemini`)

| Kebutuhan | Flag | Catatan |
|---|---|---|
| Non-interaktif | `-p`, `--prompt <teks>` | Teks ditambahkan ke isi stdin (bila ada). Karena `-p` butuh nilai, pakai kalimat tetap pendek dan kirim isi lewat stdin |
| Pilih model | `-m`, `--model <model>` | |
| Hak | `--approval-mode default\|auto_edit\|yolo\|plan` | Baca: `plan` ("read-only mode"). Edit: `auto_edit`. Hindari `yolo` dan `-y` (usang) |
| Folder tidak dipercaya | (peringatan) | Teramati: `Approval mode overridden to "default" because the current folder is not trusted`. Mode `plan`/`auto_edit` tidak berlaku sampai folder dipercaya |
| Keluaran | `-o`, `--output-format text\|json\|stream-json` | `json`: objek tunggal berisi `response` dan `stats`; galat berbentuk JSON di stderr |
| Daftar tool diizinkan | `--allowed-tools` | Ditandai usang (gunakan Policy Engine, `--policy`) |
| Keluaran mentah | `--raw-output` | Jangan: mematikan sanitasi keluaran model (ANSI) |

Teramati tanpa kredensial: JSON galat di stderr dan kode keluar 41.

## Cara memverifikasi flag

```bash
<cli> --version
<cli> --help | grep -i -E "model|print|prompt|permission|sandbox|approval|tool|budget|output"
```

Simpan hasil singkatnya di handoff (`verified_with`). Lalu jalankan `scripts/ai_cli.py --selftest`
dan satu panggilan nyata dengan tugas baca yang sepele sebelum menandai integrasi selesai.
