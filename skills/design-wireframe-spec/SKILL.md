---
name: design-wireframe-spec
description: >-
  Susun spesifikasi wireframe dan prototipe layar (teks terstruktur, bukan
  gambar) untuk screen atau alur baru: tujuan layar, elemen kunci berurutan
  prioritas visual, empat state wajib (empty, loading, error, success),
  navigasi, interaksi, validasi data, responsif, aksesibilitas, dan pemetaan ke
  komponen design system project; opsional mockup HTML statis atau sketsa SVG.
  Pakai saat user atau agen minta "wireframe", "spesifikasi layar", "prototipe
  UI", "mockup", "desain screen", "alur layar", "state layar", atau sebelum
  coding layar yang kompleks atau berisiko membingungkan, walau user tidak
  menyebut kata "spec". Bukan untuk desain visual final, design system baru,
  atau implementasi kode.
metadata:
  version: "2.3.1"
  status: active
  domain: design
  type: process
  phase: design
  roles: "designer, product-owner, developer"
  tags: "wireframe, prototype, ui-spec, ux, screen-states, mockup"
  inputs: "nama screen atau alur; user story terkait; design system dan stack UI project"
  outputs: "docs/wireframe/<screen>.md, render HTML, opsional <screen>.mockup.html, dan handoff"
  requires: "product-user-story"
  next: "arch-design, dev-ai-assisted-workflow, tool-figcraft"
  dependencies: "User story; design system proyek di AGENTS.md; opsional doc-html-render"
  limitations: "Spesifikasi teks + mockup statis, bukan desain visual final"
  example: "Buatkan wireframe spec layar form pengajuan cuti"
  last-reviewed: "2026-12-02"
---
 
# Wireframe & Prototype Spec
 
Menjelaskan **apa yang ada di layar dan bagaimana layar berperilaku** sebelum kode
ditulis. Spesifikasi teks lebih mudah ditinjau, di-diff, dan dibaca agen daripada
gambar; mockup hanya dibuat bila mempercepat keputusan.
 
## Kapan Dipakai
 
| Situasi | Tindakan |
|---|---|
| Layar atau alur baru yang kompleks (onboarding, dashboard utama, pembayaran, wizard) | Wajib spec |
| Layar yang sering membingungkan user atau punya banyak state | Wajib spec |
| Perubahan kecil pada layar yang sudah punya spec | Perbarui spec yang ada (bagian terdampak + Revision History), jangan buat berkas baru |
| CRUD standar (list, detail, form sederhana) memakai komponen design system | Cukup deskripsi di user story; spec opsional |
 
## Prinsip
 
- **Satu tujuan utama per layar.** Jika ada dua tugas utama, mungkin itu dua layar.
- **Urut prioritas visual**, bukan urutan acak: apa yang harus dilihat user pertama.
- **Empat state wajib**: empty, loading, error, success. Ini bagian yang paling sering
  terlewat dan menjadi sumber bug UX. State tambahan (forbidden, offline, partial)
  ditulis bila relevan.
- **Konkret, bukan deskriptif.** Tulis teks pesan yang sebenarnya, batas karakter,
  jumlah baris per halaman, dan ambang waktu loading. "Tampilkan pesan error" tidak
  cukup; developer harus bisa membangun tanpa menebak.
- **Pakai design system project.** Komponen, warna, dan spacing merujuk token atau
  komponen yang sudah ada (mis. Dasa UI, PicoCSS, Material 3) sesuai konvensi project.
  Tidak ada warna hex atau CSS inline di spesifikasi maupun mockup HTML. Pengecualian:
  sketsa SVG low-fi boleh memakai abu-abu netral atau `currentColor` karena SVG tidak
  punya token design system.
- **Terlacak.** Setiap elemen penting merujuk user story / acceptance criteria (AC).
  Elemen tanpa AC adalah sinyal scope creep atau AC yang belum ditulis.
## Alur Kerja
 
### 1. Baca konteks
 
- **Konvensi project**: lokasi (default `docs/wireframe/`), design system dan stack UI
  (web server-rendered, SPA, mobile), panduan aksesibilitas.
- **Spec dan komponen yang sudah ada**: cek `docs/wireframe/` dan pustaka komponen.
  Pakai ulang pola yang sudah ada agar layar baru konsisten, dan hindari spec ganda.
- **User story** yang ditunjuk: persona, acceptance criteria, NFR (performa, aksesibilitas).
- Jika user story belum ada, tanyakan dulu (interaktif) atau tulis spec dengan status
  `Provisional` dan daftar asumsi di Open Questions (non-interaktif).
### 2. Tulis spesifikasi
 
Gunakan template di bawah. Untuk setiap elemen: komponen design system yang dipakai,
data yang ditampilkan, aksi, dan rujukan AC. Untuk interaksi: pemicu, perilaku, dan
umpan balik (termasuk partial update bila stack memakainya, mis. target dan swap pada
HTMX). Untuk form: aturan validasi per field (wajib, format, batas) dan kapan validasi
jalan (saat blur atau saat submit).
 
### 3. Sketsa atau mockup (opsional)
 
| Kebutuhan | Bentuk | Lokasi |
|---|---|---|
| Struktur layout kasar | Sketsa SVG low-fidelity (kotak + label) | `docs/wireframe/img/<screen>.svg` |
| Layar web dengan stack HTML | Mockup HTML statis memakai komponen design system asli | `docs/wireframe/<screen>.mockup.html` |
| Mobile | Daftar widget/komponen per area layar + sketsa SVG | `docs/wireframe/img/<screen>.svg` |
 
Aturan mockup HTML: satu berkas, satu frame per state (empty, loading, error, success)
yang bisa dilihat berurutan, data contoh realistis (bukan "Lorem ipsum" atau "Test 1"),
dan tanpa logika bisnis. Tujuannya meninjau susunan dan perilaku, bukan menjadi
kode produksi. Nama `.mockup.html` menghindari tabrakan dengan HTML hasil render
dokumen spec. Sketsa SVG mengikuti aturan ilustrasi di skill `doc-html-render`.
 
Bila layar perlu digambar di aplikasi desain (mis. FigCraft), pakai `tool-figcraft`:
spesifikasi tetap sumber kebenaran dan gambar hanya turunannya, dicatat di bagian
"Jembatan desain". Jika spec dan gambar berbeda, ubah spec dulu lalu gambar ulang.
Tanpa alat desain, `skill wireframe docs/wireframe/<layar>.md` membuat HTML low-fi satu berkas
(satu frame per state) langsung dari tabel Key Elements dan States; pakai ini untuk tinjauan
cepat, bukan sebagai desain akhir. Hasilnya `<layar>.wireframe.html` adalah turunan spec (jangan
diedit tangan) dan berbeda dari mockup `.mockup.html` yang ditulis memakai komponen design system asli.
 
### 4. Periksa
 
- [ ] Tujuan layar satu kalimat
- [ ] Elemen kunci berurutan prioritas visual, masing-masing merujuk AC
- [ ] Pintu masuk dan keluar layar jelas (dari mana datang, ke mana setelah selesai)
- [ ] Empat state terisi dengan perilaku dan teks pesan yang konkret
- [ ] Aturan validasi dan pesan error tertulis per field (bila ada form)
- [ ] Peran/izin: siapa boleh melihat dan melakukan apa, dan tampilan bila tidak boleh
- [ ] Responsif: apa yang disembunyikan, ditumpuk, atau dipindah di layar kecil
- [ ] Aksesibilitas: label, urutan fokus, kontras, pesan error yang terbaca screen reader
- [ ] Komponen dan token dari design system project; tanpa warna hex atau CSS inline
- [ ] Halaman daftar tidak memakai form inline: aksi tambah dimulai dari tombol/link
      (modal `<dialog>` hanya untuk ≤ 3 field; > 3 field atau textarea panjang dibuka di
      halaman baru)
- [ ] Aksi destruktif (hapus, batalkan) punya konfirmasi atau undo
- [ ] Hal di luar cakupan ditulis; pertanyaan terbuka punya pemilik
### 5. Simpan, render, serah terima
 
Simpan `docs/wireframe/<screen>.md`, render dengan `doc-html-render`
(`--logo-text UI`). Akhiri dengan:
 
```yaml
wireframe_handoff:
  path: docs/wireframe/<screen>.md
  mockup: docs/wireframe/<screen>.mockup.html   # atau null
  status: draft
  stories: [US-001, US-003]
  components: [form, table, dialog, toast]
  states_covered: [empty, loading, error, success]   # tambah forbidden/offline bila ada
  open_questions: []
  suggested_next: [arch-design]
```
 
## Template
 
```markdown
# Wireframe: <Nama Screen>
 
| Field | Value |
|---|---|
| Version | 0.1 |
| Status | Draft / Provisional / Review / Approved |
| Date | YYYY-MM-DD |
| User Stories | US-001, US-003 |
| Platform | Web / Mobile / Keduanya |
| Design System | <dari konvensi project> |
| Peran | <mis. Pegawai, Atasan, Admin> |
 
## 1. Purpose
<Satu tugas utama yang harus bisa diselesaikan user di layar ini.>
 
## 2. Navigation
| Masuk dari | Keluar ke | Kondisi |
|---|---|---|
 
## 3. Key Elements
| # | Elemen | Komponen | Data / Isi | Aksi | AC |
|---|---|---|---|---|---|
| 1 | | | | | US-001 AC-1 |
 
## 4. Data & Validation
| Field | Wajib | Format / Batas | Pesan error |
|---|---|---|---|
 
## 5. States
| State | Kapan | Tampilan & perilaku | Teks / pesan |
|---|---|---|---|
| Empty | | | |
| Loading | | | |
| Error | | | |
| Success | | | |
| Forbidden (opsional) | | | |
 
## 6. Interactions
| Pemicu | Perilaku | Umpan balik |
|---|---|---|
 
## 7. Responsive
<Perubahan susunan di layar kecil dan besar.>
 
## 8. Accessibility
<Label, urutan fokus, kontras, pengumuman perubahan untuk screen reader.>
 
## 9. Sketch / Mockup
<Tautan sketsa SVG atau mockup HTML, atau `_N/A_`.>
 
### Jembatan desain (opsional)
<Bila digambar di alat desain: path berkas, nama frame per state, tautan ekspor.
Spesifikasi tetap sumber kebenaran. Atau jalur tanpa alat: `skill wireframe` menghasilkan
`<layar>.wireframe.html`. Atau `_N/A_`.>
 
## 10. Out of Scope
- 
 
## 11. Open Questions
| ID | Question | Owner | Blocking? |
|---|---|---|---|
 
## 12. Revision History
| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | YYYY-MM-DD | | Draft awal |
```
 
## Best Practice & Kesalahan Umum
 
| Kesalahan umum | Akibat | Perbaikan |
|---|---|---|
| Hanya menggambar happy path | Bug UX di empty/error saat QA | Isi keempat state sebelum status Review |
| Pesan error generik ("Terjadi kesalahan") | User tidak tahu tindakan berikutnya | Tulis penyebab + langkah pemulihan |
| Elemen tanpa rujukan AC | Scope creep tak terlacak | Tambah AC ke user story atau hapus elemen |
| Spec dan mockup berbeda | Developer mengikuti yang salah | Spec sumber kebenaran; perbarui mockup dari spec |
| Mengunci warna/ukuran di spec | Melanggar design system | Rujuk token atau komponen |
 
## Risiko
 
| Risiko | Mitigasi |
|---|---|
| User story belum final, spec cepat usang | Status `Provisional`, asumsi dicatat di Open Questions |
| Spec terlalu detail menjadi desain visual | Batasi pada struktur dan perilaku; visual mengikuti design system |
| Mockup dianggap produk jadi | Beri label "mockup statis" dan tautkan ke spec |
 