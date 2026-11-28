# Perintah dan contoh FigCraft

Daftar isi: Contoh batch · Pola wireframe · Kelompok perintah · Impor dan ekspor

## Contoh batch

Frame berisi teks dalam satu langkah undo. `as` menamai hasil, `{"$ref": "kartu"}` memakainya:

```json
[
  {"command": "node.create", "as": "kartu",
   "params": {"type": "frame", "name": "Kartu", "x": 0, "y": 0, "width": 200, "height": 100,
              "props": {"fill": "#EEF2FF"}}},
  {"command": "node.create",
   "params": {"type": "text", "text": "Halo", "x": 20, "y": 30, "parent": {"$ref": "kartu"}}}
]
```

Nama perintah dan parameter bisa berbeda antarversi. Cari dulu dengan `list_commands`
(filter `node`, `layout`, `style`) dan baca parameternya sebelum menyusun batch besar.

## Pola wireframe

1. Buat frame perangkat (mis. 390x844 untuk mobile, 1440x900 untuk desktop) dengan auto layout vertikal.
2. Isi dari atas ke bawah mengikuti prioritas visual di spesifikasi: header, konten utama, aksi utama, aksi sekunder.
3. Komponen berulang (tombol, input, kartu) dibuat sekali sebagai komponen lalu dipakai sebagai instance.
4. Beri nama `Layar / state` pada tiap frame; susun keempat state berdampingan.
5. Tandai interaksi dengan perintah prototipe (`proto.*`) hanya bila spesifikasi mendefinisikannya.

## Kelompok perintah

| Awalan | Isi |
|---|---|
| node, shape, frame, text, vector, image, section | Membuat dan mengatur layer |
| edit, select, object, transform, arrange | Edit, seleksi, ganti nama, urutan |
| align, distribute, layout, grid, guide | Perataan, auto layout, grid |
| fill, stroke, effect, paint, style | Warna, garis, bayangan, gaya bersama |
| component, instance, library | Komponen dan pustaka |
| variable | Variabel dan mode (mis. Terang/Gelap) |
| proto, widget | Prototipe dan interaksi |
| page, file, doc, version, branch | Halaman, berkas, versi |
| comment, annotation, collab | Komentar, anotasi, kolaborasi |
| dev, inspect, codeConnect, measure | Mode pengembang, ukur, pemetaan komponen ke kode |
| export, plugin, pref, view, tool | Ekspor, plugin, preferensi, tampilan |

Daftar lengkap: `figcraft-cli commands > perintah.txt`.

## Impor dan ekspor

- Buka: `.figcraft`, `.penpot`, `.json`, `.svg`, gambar; `.fig` dan `.sketch` sebisanya.
- Ekspor: PNG, JPG, WebP, SVG, PDF; `.fig` eksperimental.
- Ekspor dengan `path` menulis ke disk; pastikan path berada di folder yang diizinkan.
