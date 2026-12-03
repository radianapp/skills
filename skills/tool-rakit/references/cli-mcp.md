# RAKIT: Referensi CLI dan MCP (terverifikasi)

Sumber: kode `rakit-cli` 3.3.5 (`cli/src/rakit_cli`: `main.py`, `mcp_server.py`, `claim.py`,
`verification.py`, `path_fence.py`, `security.py`, `tasks_parser.py`), dibaca 2026-12-03.
Versi lain bisa berbeda: bila perilaku tidak cocok, cek `rakit <perintah> --help` dan versi terpasang.
Belum diuji: eksekusi terhadap server RAKIT sungguhan.

## Prinsip pembacaan keluaran

- Setiap perintah mencetak JSON (satu baris bila dipipa). Baca kunci `status` dan kode keluar,
  jangan menyimpulkan dari ada tidaknya error.
- Kode keluar: `0` berhasil, `1` ditolak atau gagal, `2` salah pakai atau prasyarat hilang.
  Pengecualian penting: **`rakit sync` selalu keluar 0 walau luring**; periksa `progress_sync_status`.

## Perintah CLI

| Perintah | Fungsi | Hal yang perlu diwaspadai |
|---|---|---|
| `rakit init --project <slug> [--api-url] [--token] [--mcp] [--no-skill]` | Ikat folder ke proyek, pasang skill `rakit` bawaan | Token sebaiknya lewat env `RAKIT_API_TOKEN`, bukan argumen |
| `rakit token [<TOKEN>]` | Tanpa argumen: periksa token (`token_configured`/`token_missing`) | Keluaran memuat token tersamar; jangan disalin ke laporan |
| `rakit scan [--no-persist]` | Pindai TASKS.md dan struktur aman, simpan draf tiket ke BACKLOG | Bawaan **menyimpan** ke server; `--no-persist` untuk pratinjau |
| `rakit next [--claim] [--worktree]` | Daftar tiket READY (`claimable`/`blocked`); `--claim` klaim teratas | `--worktree` membuat git worktree terisolasi (cabang `rakit/<kunci>`) |
| `rakit start <KEY>` | Klaim (lease) tiket, tulis `.rakit/PROMPT.md` | Ditolak server: `status: claim_rejected`, kode keluar 1, ikatan lokal tidak disimpan |
| `rakit prompt [<KEY>]` | Unduh spesifikasi tiket ke `.rakit/PROMPT.md` | |
| `rakit heartbeat [--ticket]` | Perpanjang lease tanpa sinkron | `lease_lost` = kode keluar 1: berhenti |
| `rakit sync [--note \| --note-file F] [--input-tokens ...]` | Hitung progres, antre idempoten, POST ke server, heartbeat | Dua arah: dapat **menulis TASKS.md** (centang dari tiket DONE di server); selalu keluar 0 |
| `rakit usage --input-tokens N --output-tokens N` | Catat pemakaian token ke buku besar | Hanya angka nyata dari penyedia |
| `rakit verify [...]` | Jalankan perintah `rakit.yaml`, cek pagar, kirim hasil ke server | Lihat bagian Verifikasi |
| `rakit close [<KEY>] [--approve-g2] [--pr-url] [--note]` | Gerbang G3 di server sampai DONE | Keputusan manusia; `--approve-g2` ikut mengesahkan G2 |
| `rakit docs pull`, `rakit changelog html`, `rakit evidence sync` | Dokumen pasca-G3, HTML changelog, unggah bukti yang diminta peninjau | |
| `rakit worktree add <path>`, `rakit install-hook`, `rakit generate-guides`, `rakit runner ...` | Folder kerja agen, hook post-commit, draf AGENTS.md, daemon runner | Di luar skill ini kecuali diminta |

**Tidak ada `rakit status` dan tidak ada CLI `ask-human`.** Status hanya lewat MCP `rakit_status`
atau `scripts/rakit_probe.py`; eskalasi lewat MCP atau pesan ke user.

## Tool MCP (`rakit-mcp`, stdio)

| Tool | Yang sebenarnya dilakukan |
|---|---|
| `rakit_status` | Membaca ikatan lokal dan progres TASKS.md: `project_slug`, `active_ticket_key`, `tasks_completed`, `tasks_total`, `next_open_task`. Tidak menghubungi server |
| `rakit_list_ready_tickets` | Mengambil tiket READY dari server (`next_ticket_key`) |
| `rakit_claim_ticket` | Klaim ke server dan simpan ikatan; `CLAIM_REJECTED` bila ditolak, `WORKSPACE_NOT_INITIALIZED` bila belum init |
| `rakit_sync_progress` | **Hanya menyusun muatan tersamar** (dan mencatat token bila diberi). **Tidak mengirim progres ke server**: untuk sinkron nyata jalankan `rakit sync` |
| `rakit_report_usage` | Mencatat pemakaian token ke buku besar |
| `rakit_ask_human` | **Hanya menyiapkan** `{paused_status: NEEDS_HUMAN, question}` secara lokal. Tidak memanggil server (pemanggilan `ask-human` ke server dilakukan daemon runner). Tanpa jawaban di chat, manusia belum tahu |

## Lease dan konflik antar-agen

- TTL lease 30 menit; `rakit sync`, `rakit verify`, dan `rakit heartbeat` memperpanjang. Kerja panjang
  tanpa ketiganya membuat tiket lepas dan bisa diklaim agen lain.
- Klaim ditolak 409: tiket dipegang agen lain, terkunci prasyarat, atau batas agen paralel tercapai.
  Jangan paksa atau ulangi tiket yang sama; pilih lain dengan `rakit next --claim --worktree`.
- Kode server `PARALLEL_LIMIT_REACHED`: berhenti dan laporkan. `LEASE_NOT_HELD` atau
  `LEASE_HOLDER_CHANGED`: tiket sudah dicabut atau pindah; berhenti, jangan commit lagi untuk tiket itu.
- Status klaim `saved_locally_offline` atau `offline_fallback: ...` berarti **lease belum
  terkonfirmasi server**; katakan itu ke user.
- Satu agen, satu tiket, satu folder kerja. Env `RAKIT_AGENT` (mis. `claude-code`) menandai klaim
  sebagai agen AI; tanpa itu klaim tercatat sebagai notebook manual.

## Verifikasi (`rakit verify`)

- Menjalankan `verification.lint_command` dan `verification.test_command` dari `rakit.yaml`
  (`e2e_command` bila `--e2e`), berhenti di kegagalan pertama; batas waktu bawaan 600 detik.
- Asal bukti di laporan: `executed` (CLI menjalankan, exit code terukur), `reported` (dari `--note`
  atau `--log`, **tidak diverifikasi**, juga bila `--no-run` atau tak ada perintah terkonfigurasi),
  `simulated` (`--simulate`, hanya bila proyek mengizinkan; jangan dipakai).
- **Tidak memeriksa apakah semua to-do TASKS.md sudah `[x]`**; itu tanggung jawab agen. TASKS.md
  harus ada (kode keluar 2 bila tidak).
- Pagar jalur: `forbidden_paths` selalu memblokir; berkas di luar `allowed_paths` hanya peringatan
  kecuali `--strict-paths`. Berkas pendamping (`TASKS.md`, `CHANGELOG.md`, `.rakit/`, `rakit.yaml`,
  `AGENTS.md`, `.gitignore`, `.agents/`) selalu lolos. Berkas yang diubah dihitung dari git
  (`--base` untuk ref dasar).
- Hasil: `status: ready_for_qa` (keluar 0) atau `verification_failed` (keluar 1). Kunci lain:
  `server_verify_status`, `ticket_status`, `path_fence`, `evidence`, `evidence_hint`.
- Bukti visual: tangkapan layar atau rekaman asli (`--evidence-file` atau folder
  `verification.evidence_dir`, mis. `test-results/{ticket}`, diekspor sebagai `RAKIT_EVIDENCE_DIR`).
  Dilarang membuat gambar dari teks atau mockup. Video hanya dicatat kecuali `--upload-video`;
  `*.mp4`/`*.webm` otomatis masuk `.gitignore`. Tiket tanpa layar cukup dengan log verifikasi.
- `--auto-close` mengesahkan G2 dan G3 sampai DONE tanpa peninjau manusia: hanya bila user
  memintanya secara eksplisit untuk tiket itu.

## Pagar rahasia RAKIT

- `rakit scan` melewati `.git`, `.venv`, `node_modules`, `build`, `secrets`, `.rakit`, berkas titik,
  `*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.keystore`, `*.jks`, `*.sqlite3`, `id_rsa*`, `id_ed25519*`.
- `redact_sensitive_text` menyensor pola `token|api_key|secret|password = nilai`, `gh[pousr]_...`,
  `sk-...` pada catatan sync, pertanyaan, dan log verifikasi. Ini jaring pengaman, bukan izin:
  jangan menulis rahasia ke catatan.
- **`.rakit/workspace.json` memuat `api_token`.** Jangan dibuka, dicetak, atau di-commit
  (`rakit init` membuat `.rakit/.gitignore`). Gunakan `rakit token` atau `scripts/rakit_probe.py`.
