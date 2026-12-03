# Menyambungkan FigCraft ke agen AI

Daftar isi: Cara kerja · Claude Code · Claude desktop (Cowork) · Agen lain · Port dan keamanan · Verifikasi · Headless

## Cara kerja

```
Agen (klien MCP) ──stdio──► figcraft-cli mcp --attach PORT ──TCP 127.0.0.1:PORT──► figcraft (aplikasi, --control PORT)
```

- Aplikasi harus dibuka dengan `--control PORT`. Dibuka biasa dari Start Menu berarti server
  MCP tidak bisa menempel (status gagal terhubung).
- Port hanya bisa ditetapkan saat aplikasi dimulai; ganti port berarti menutup dan membuka ulang.
- Lokasi pemasangan bawaan Windows: `C:\Program Files\FigCraft\` berisi `figcraft.exe` (aplikasi)
  dan `figcraft-cli.exe` (CLI dan server MCP). Sesuaikan bila dipasang di tempat lain.

## Claude Code

Sekali saja (scope user, aktif di semua proyek):

```powershell
claude mcp add --scope user figcraft -- "C:\Program Files\FigCraft\figcraft-cli.exe" mcp --attach 9229
```

Untuk satu proyek saja, ganti dengan `--scope project` (tersimpan di `.mcp.json` proyek).
Hapus: `claude mcp remove figcraft -s user`.

Tiap sesi: buka FigCraft dengan port kontrol, lalu di Claude Code jalankan `/mcp` dan pastikan
`figcraft` berstatus connected. Bila FigCraft dibuka setelah Claude Code berjalan, pilih
reconnect pada `figcraft`.

Peluncur yang berguna (taruh di folder alat milik user): skrip yang membuka `figcraft.exe --control 9229`,
menunggu port aktif, dan menampilkan status MCP (`claude mcp get figcraft`).

## Claude desktop (Cowork)

Tambahkan di konfigurasi aplikasi (Settings, Developer, Edit Config), di dalam `mcpServers`:

```json
"figcraft": {
  "command": "C:\\Program Files\\FigCraft\\figcraft-cli.exe",
  "args": ["mcp", "--attach", "9229"]
}
```

Tutup lalu buka lagi aplikasi Claude, pastikan FigCraft sudah berjalan dengan port kontrol, lalu
minta agen memuat ulang daftar tool. Server lokal akan tampil sebagai tool tambahan pada sesi.

Jalan pintas di Windows: skrip peluncur `start-figcraft.ps1` (parameter `-Register` mendaftarkan MCP, `-Status` memeriksa aplikasi dan MCP, `-Shortcut` membuat pintasan Desktop, `-ReadRoot`/`-WriteRoot` membatasi folder). Skrip ini milik pengguna dan tidak disertakan di repo skill.

## Agen lain (Codex, Gemini CLI, OpenCode, Cursor)

Semua klien MCP stdio memakai perintah yang sama:
`figcraft-cli.exe mcp --attach 9229`. Daftarkan di berkas konfigurasi MCP klien masing-masing
(format JSON `command` + `args` seperti di atas, atau perintah `mcp add` bila klien punya).

## Port dan keamanan

- Tersedia di Linux sebagai AppImage (`FigCraft.AppImage cli mcp`) dan macOS (berkas `figcraft-cli` terpisah); path di atas untuk Windows.
- Panggilan melalui `--attach` tidak diulang otomatis setelah kegagalan transport: periksa dokumen dulu.

- Pakai port lain bila 9229 terpakai (mis. 9300): buka aplikasi dengan `--control 9300` dan
  daftarkan server dengan `--attach 9300` yang sama.
- Batasi folder: `figcraft.exe --control 9229 --automation-read-root D:\proyek --automation-write-root D:\proyek\docs\desain`.
  Server `--attach` mengikuti batas yang diberikan saat aplikasi dibuka.
- Tutup FigCraft bila tidak dipakai agen. Jangan membuka port ke jaringan.

## Verifikasi

1. `claude mcp get figcraft` (Claude Code) atau lihat daftar tool di klien: `figcraft` harus connected.
2. Panggil `inspect_ui` lalu `inspect_document`: keduanya harus mengembalikan data, bukan galat.
3. Gambar satu persegi dengan `create_node`, ambil `screenshot`, lalu `undo`.

## Headless (tanpa jendela)

`figcraft-cli.exe mcp` tanpa `--attach` menjalankan mesin dalam proses, tanpa aplikasi. Cocok
untuk otomasi dan CI (render dan ekspor berkas `.figcraft`), tapi user tidak melihat perubahan
langsung. Perintah CLI berguna:

```powershell
figcraft-cli info desain.figcraft
figcraft-cli export desain.figcraft -o out --scale 2     # satu PNG per frame
figcraft-cli render desain.figcraft -o halaman.png
figcraft-cli run skrip.json --in desain.figcraft --out hasil.figcraft
```

Subperintah lain: `convert <masuk> <keluar>`, `commands [--json] [--filter TEKS]`,
`plugin publish <folder> --server ws://host:port/`, dan `perf`. Sesi headless juga dapat memakai
perintah `collab.*` untuk sesi bersama: jangan menghosting atau membagikan sesi untuk desain
rahasia. Kode keluar: argumen salah 2, kegagalan lain 1.

Opsi `--no-system-fonts` (atau `FIGCRAFT_NO_SYSTEM_FONTS=1`) membuat render konsisten di semua mesin.
