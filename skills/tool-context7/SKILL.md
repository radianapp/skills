---
name: tool-context7
description: >-
  Ambil dokumentasi library/framework terbaru dari Context7 (MCP resolve-
  library-id dan query-docs) sebelum menjawab pertanyaan setup, konfigurasi,
  API, atau menulis kode yang memakai library, agar tidak bergantung pada
  pengetahuan training yang mungkin usang. Pakai saat user menyebut
  library/framework tertentu (React, Next.js, Django, Prisma, dll.), meminta
  contoh kode library, atau menyebut versi tertentu. Butuh MCP Context7
  terpasang; bila tidak ada, sebutkan dan gunakan dokumentasi resmi.
metadata:
  version: "1.0.0"
  status: active
  domain: tool
  type: tool
  phase: build
  roles: "developer, architect"
  tags: "context7, mcp, documentation, library, up-to-date-docs"
  inputs: "pertanyaan tentang library/framework"
  outputs: "jawaban/kode berdasarkan dokumentasi terkini dengan versi disebut"
  requires: ""
  next: ""
  dependencies: "MCP server Context7 (resolve-library-id, query-docs)"
  limitations: "Hanya library yang terindeks Context7; tetap verifikasi untuk versi yang sangat baru"
  example: "Bagaimana konfigurasi middleware di Next.js 15?"
  last-reviewed: "2026-11-28"
---

# Context7: Dokumentasi Library Terkini

## Langkah

1. **Resolve ID library:** panggil `resolve-library-id` dengan `libraryName` (nama library
   dari pertanyaan) dan `query` (pertanyaan lengkap user).
2. **Pilih yang paling cocok:** nama paling persis, paket resmi (bukan fork), skor
   dokumentasi lebih tinggi, dan versi yang disebut user (mis. "React 19") bila ada ID
   khusus versi.
3. **Ambil dokumentasi:** `query-docs` dengan `libraryId` terpilih (mis. `/vercel/next.js`)
   dan pertanyaan spesifik user.
4. **Jawab** memakai isi dokumentasi: sebutkan versi yang dirujuk, sertakan contoh kode
   dari dokumentasi, dan beri tahu bila jawaban berbeda dari praktik lama.

## Aturan

- Kirim pertanyaan lengkap sebagai `query` agar hasil relevan.
- Jangan mengirim kode rahasia, token, atau data pribadi ke query.
- Bila MCP Context7 tidak tersedia atau library tidak ditemukan, katakan terus terang dan
  rujuk dokumentasi resmi; tandai bagian jawaban yang berasal dari pengetahuan umum.
- Konvensi proyek (versi yang dipakai di lockfile, skill `stack-*`) tetap diutamakan; cek
  versi terpasang (`package.json`, `pyproject.toml`) sebelum memilih dokumentasi versi.
