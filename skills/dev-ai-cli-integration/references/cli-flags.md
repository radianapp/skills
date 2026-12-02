# Flag AI CLI yang Relevan

Daftar ini adalah titik awal, bukan sumber kebenaran. Flag berubah antar versi: jalankan
`<cli> --help` dan, untuk Claude Code, `claude plugin eval --help` pada versi yang akan dipakai,
lalu catat versinya di handoff.

## Claude Code (`claude`)

Diverifikasi dari `claude --help` pada v2.1.332:

| Kebutuhan | Flag | Catatan |
|---|---|---|
| Mode non-interaktif | `-p`, `--print` | Prompt sebagai argumen; hasil dicetak ke stdout |
| Pilih model | `--model <model>` | Alias (`sonnet`, `opus`, `fable`) ikut model terbaru; atau nama model lengkap |
| Model cadangan | `--fallback-model <model>` | Dipakai bila model utama sibuk (hanya mode print) |
| Batasi tool | `--allowedTools <daftar>` | Tugas baca: `Read,Glob,Grep`. Pola `Bash(python scripts/*)` membatasi perintah |
| Larang tool | `--disallowedTools <daftar>` | Pagar tambahan di atas allowedTools |
| Mode izin | `--permission-mode <mode>` | Pilihan: `acceptEdits`, `auto`, `bypassPermissions`, `manual`, `dontAsk`, `plan`. Untuk edit terkontrol pakai `acceptEdits`; hindari `bypassPermissions` |
| Format keluaran | `--output-format text\|json\|stream-json` | `json` = satu hasil; `stream-json` untuk progres langsung |
| Batas biaya | `--max-budget-usd <angka>` | Hanya mode print |
| Tanpa jejak sesi | `--no-session-persistence` | Sesi tidak disimpan ke disk |
| Instruksi tambahan | `--append-system-prompt <teks>` | Menambah, bukan mengganti, prompt sistem |
| Cek login | `claude auth` | Sub-perintah pengelolaan autentikasi; jalankan `claude auth --help` |

Menjalankan test case skill: `claude plugin eval <folder-skill>` dengan opsi (diverifikasi dari
`claude plugin eval --help`): `--model`, `--judge-model` (default juri: haiku), `--runs <n>`,
`--case <glob>`, `--tag`, `-j/--concurrency`, `--allow-tools`, `--scaffold`, `--threshold`,
`--max-cost-usd`, `--json [path]`, `--report <path>`, `--no-publish`. Tanpa `--no-publish`,
laporan dapat dipublikasikan ke claude.ai bila akun mendukung; tambahkan `--no-publish` jika
hasil tidak boleh keluar dari mesin.

## Codex dan Gemini CLI

Tidak diverifikasi di lingkungan penulisan skill ini. Pola yang dipakai repo contoh:

| CLI | Non-interaktif | Model |
|---|---|---|
| Codex | `codex exec "<prompt>"` | `-m <model>` |
| Gemini | `gemini -p "<prompt>"` | `-m <model>` |

Cek sendiri: flag hak akses (otomatis menyetujui edit, mode hanya baca) berbeda dan
berubah. Jangan memakai flag "full auto" untuk tugas yang hanya perlu membaca; jika CLI tidak
punya mode hanya-baca yang jelas, jalankan di salinan folder atau tolak tugas baca lewat CLI itu.

## Cara memverifikasi flag

```bash
<cli> --version
<cli> --help | grep -i -E "model|print|permission|tool|budget|output"
```

Simpan hasil singkatnya di handoff (`verified_with`).
