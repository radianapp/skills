# Referensi MCP: `radian-kit`

`kit mcp` menjalankan server lokal via `stdio` (JSON-RPC 2.0, satu pesan JSON per baris), tanpa akses jaringan dan tanpa tool shell bebas.

## Enam Tool MCP

| Tool | Fungsi |
|---|---|
| `search_objects` | Cari objek katalog per kata kunci atau stack (`django`, `fastapi`, `flutter`) |
| `get_object_info` | Detail satu objek: versi, parameter, prasyarat, kunci env, dan wiring |
| `plan_project` | Susun rencana pemasangan; mengembalikan `plan_id` tanpa mengubah disk |
| `apply_project` | Terapkan rencana berdasarkan `plan_id` (rollback otomatis bila gagal) |
| `verify_project` | Periksa checksum, wiring registry, dan kontrak env proyek |
| `get_design_md` | Baca `DESIGN.md` dan token desain proyek target |

## Pemasangan di Klien AI

- **Claude Code (global):**
  ```bash
  claude mcp add --scope user radian-kit -- kit mcp
  ```
- **Claude Code (tanpa instalasi global):**
  ```bash
  claude mcp add --scope user radian-kit -- uv run --no-sync --directory <folder-radian-kit> kit mcp
  ```
- **Klien berbasis `mcpServers` (Cursor, Antigravity, dll.):**
  ```json
  { "mcpServers": { "radian-kit": { "command": "kit", "args": ["mcp"] } } }
  ```

## Catatan Operasional

- `plan_id` disimpan di memori server; jika server restart, ulangi `plan_project` sebelum `apply_project`.
- Pada Windows, saat server MCP berjalan dari `.venv` repo, `radian-kit.exe` terkunci. Tutup sesi yang memegang MCP bila perlu memperbarui dependensi repo `radian-kit`.
