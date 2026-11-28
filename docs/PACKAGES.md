# Paket Kerja, Lead Agent, dan Agen

| Field | Value |
|---|---|
| Version | 1.0 |
| Date | 2026-11-28 |
| Berlaku untuk | `packages/*.yaml`, `roles/*.yaml`, Lead Agent / orkestrator (mis. Nakhoda) |

## 1. Ringkasan

Skill saja belum cukup untuk menyelesaikan pekerjaan besar. Dibutuhkan empat lapis:

| Lapis | Isi | Disimpan di | Contoh |
|---|---|---|---|
| **Skill** | Satu keahlian yang bisa dipakai ulang | `skills/<nama>/SKILL.md` | `media-video-script`, `product-prd` |
| **Role (agen)** | Siapa yang bekerja: skill + tools + kepada siapa serah terima | `roles/<role>.yaml` | `scriptwriter`, `developer` |
| **Paket** | Resep kerja: tahapan, agen per tahap, output, gate persetujuan | `packages/<id>.yaml` | `video-viral`, `fitur-software` |
| **Kerjaan (job)** | Satu eksekusi paket dengan input nyata | aplikasi orkestrator | "Video promo produk X untuk TikTok" |

Koreksi kecil atas gambaran awal: **Lead Agent tidak memegang skill domain** seperti
menulis naskah atau editing. Lead Agent memegang skill **orkestrasi** (menjalankan paket,
memeriksa handoff, eskalasi ke manusia). Skill domain dipegang agen pekerja. Dengan begitu
Lead Agent tetap ringan dan bisa menjalankan paket apa pun.

## 2. Diagram

![Struktur paket: manusia, Lead Agent, agen pekerja, dan gate](img/paket-agen.svg)

## 3. Contoh: Paket "Membuat Video Viral"

| Tahap | Agen | Skill | Output | Gate manusia |
|---|---|---|---|---|
| S1 Riset tren & audiens | content-strategist | `marketing-trend-research` | brief-tren.md | - |
| S2 Konsep & hook | content-strategist | `media-hook-ideation` | 3 konsep + hook 3 detik | Pilih 1 konsep |
| S3 Naskah | scriptwriter | `media-video-script` | naskah.md | Setujui naskah |
| S4 Storyboard & aset | video-editor | `media-storyboard` | storyboard + aset | - |
| S5 Suara & musik | video-editor | `media-voiceover` | voiceover + musik berlisensi | - |
| S6 Editing & subtitle | video-editor | `media-video-editing` | video.mp4 9:16 + .srt | - |
| S7 Thumbnail & caption | marketer | `marketing-caption-seo` | thumbnail + caption + hashtag | - |
| S8 QA konten | video-editor | `media-content-qa` | checklist lisensi, klaim, format | Setujui publikasi |
| S9 Publikasi & ukur | marketer | `marketing-publish-analytics` | laporan 48 jam / 7 hari | - |

| Agen | Skill | Tools |
|---|---|---|
| **Lead Agent** | `meta-package-runner`, `agent-handoff`, `agent-ask-human` | katalog, papan tugas, notifikasi |
| content-strategist | `marketing-trend-research`, `media-hook-ideation` | web search, analitik sosial |
| scriptwriter | `media-video-script` | - |
| video-editor | `media-storyboard`, `media-voiceover`, `media-video-editing`, `media-content-qa` | ffmpeg, image generation, text-to-speech |
| marketer | `marketing-caption-seo`, `marketing-publish-analytics` | penjadwal media sosial, analitik |

Nama skill `media-*` dan `marketing-*` di atas adalah **usulan nama** untuk skill yang belum
ada (tercatat sebagai Skill Direncanakan), bukan skill yang sudah tersedia. Sebelum membuatnya,
cari dulu skill yang sudah ada (`skill find video`); misalnya bagian editing bisa memakai
skill resmi Remotion (`remotion-dev/skills`) lewat `skill vendor add`.

Status saat ini: paket ini **draft**; dari 13 skill yang dibutuhkan baru `doc-html-render`
yang tersedia. Daftar lengkap dan kesiapannya ada di `index.html` bagian Paket Kerja, atau
`python scripts/skills_catalog.py packages`.

## 4. Cara Lead Agent Menjalankan Paket

1. **Terima kerjaan** dan cocokkan dengan paket (berdasarkan `when_to_use`), atau minta
   manusia memilih paket.
2. **Periksa kesiapan**: semua skill dan role tersedia; jika tidak, laporkan tahap yang
   tidak bisa dijalankan.
3. **Susun rencana** per tahap dari input kerjaan.
4. **Delegasikan** tahap ke agen sesuai role; agen bekerja dengan skill dan tools-nya.
5. **Periksa handoff** setiap tahap (blok `*_handoff`): output ada, lengkap, sesuai format.
6. **Berhenti di gate**: kirim ringkasan ke manusia, lanjut hanya setelah disetujui.
7. **Tutup**: kumpulkan artefak, laporan akhir (HTML), dan catat pelajaran untuk paket.

## 5. Membuat Paket Baru

```yaml
id: nama-paket            # sama dengan nama file
name: Nama yang Mudah Dibaca
version: "0.1.0"
status: draft             # draft | active
goal: Hasil akhir yang diharapkan
when_to_use: Kapan paket ini dipilih
inputs: [ ... ]
outputs: [ ... ]
lead:
  role: lead-agent
  skills: [meta-package-runner, agent-handoff, agent-ask-human]
stages:
  - id: S1
    name: Nama tahap
    agent: <role di roles/>
    skills: [<skill>]
    output: <artefak>
    gate: <persetujuan manusia, opsional>
metrics: [ ... ]
risks: [ ... ]
```

Lalu jalankan `python scripts/skills_catalog.py build`. Skill yang belum ada otomatis
masuk daftar **Skill Direncanakan**, sehingga paket sekaligus menjadi roadmap skill.

## 6. Kerjaan Kustom (tanpa paket)

Untuk permintaan yang tidak cocok dengan paket mana pun, Lead Agent boleh menyusun
**paket ad-hoc**: memilih role dan skill dari katalog (`catalog.json`, berdasarkan tag dan
fase), menampilkan rencana ke manusia untuk disetujui, lalu menjalankannya. Jika pola yang
sama muncul berulang, simpan sebagai paket baru di `packages/`.

## 7. Checklist Paket Siap Aktif

- [ ] Semua skill di tahap dan Lead Agent tersedia (bukan rencana)
- [ ] Setiap tahap punya output yang bisa diperiksa
- [ ] Gate manusia ada sebelum keputusan berisiko (publikasi, rilis, biaya)
- [ ] Role yang dipakai ada di `roles/` dengan tools yang jelas
- [ ] Minimal satu kerjaan uji coba selesai end-to-end
- [ ] Status diubah dari `draft` ke `active`

## 8. Risiko

| Risiko | Mitigasi |
|---|---|
| Lead Agent mengerjakan semuanya sendiri | Lead hanya memegang skill orkestrasi; skill domain di agen pekerja |
| Gate dilewati demi kecepatan | Gate ditulis di paket dan ditegakkan orkestrator, bukan diserahkan ke agen |
| Paket menunggu skill yang belum ada | `skills_catalog.py packages` menunjukkan tahap yang belum siap |
| Konten melanggar lisensi atau klaim | Tahap QA konten + gate publikasi |
