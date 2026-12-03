# User Stories: Pengajuan Cuti Karyawan

| Field | Value |
|---|---|
| Version | 1.0 |
| Status | Agreed |
| Date | 2026-11-28 |
| Source PRD | docs/prd/team-leave-request.md (v1.0, Approved) |
| Author | Tim Produk |
| Estimation Scale | Fibonacci 1, 2, 3, 5, 8, 13 (indikatif) |

## Backlog Summary
| ID | Judul | Epic | FR | Prioritas | Estimasi | Status |
|---|---|---|---|---|---|---|
| US-001 | Mengisi form pengajuan cuti | E-01 | FR-01 | Must | 3 | Agreed |
| US-002 | Atasan menyetujui atau menolak pengajuan | E-01 | FR-02 | Must | 3 | Agreed |
| US-003 | Notifikasi pengajuan baru ke atasan | E-01 | FR-02 | Must | 2 | Agreed |
| US-004 | Laporan saldo cuti bulanan untuk HR | E-02 | FR-03 | Must | 5 | Agreed |
| US-005 | Karyawan melihat saldo cuti | E-02 | FR-04 | Should | 2 | Agreed |
| US-006 | Spike: kriteria saran tanggal cuti | E-03 | FR-05 | Should | 2 hari (timebox) | Agreed |
| US-007 | Saran tanggal cuti | E-03 | FR-05 | Should | ? | Agreed |

## Traceability Matrix
| FR | Prioritas FR | Story | Catatan |
|---|---|---|---|
| FR-01 | Must | US-001 | |
| FR-02 | Must | US-002, US-003 | |
| FR-03 | Must | US-004 | |
| FR-04 | Should | US-005 | |
| FR-05 | Should | US-006, US-007 | US-007 menunggu Spike US-006 |

## Epic E-01: Pengajuan dan persetujuan
Karyawan mengajukan cuti dan atasan langsung memutuskannya. Goal terkait: G-01.

### US-001: Mengisi form pengajuan cuti
**Story**: Sebagai karyawan, saya ingin mengisi form pengajuan cuti, sehingga atasan langsung saya menerima permintaan tanpa formulir kertas.

| Atribut | Nilai |
|---|---|
| Source | FR-01 · G-01 |
| Priority | Must |
| Estimate | 3 (indikatif) |
| Dependencies | - |
| Status | Agreed |

**Acceptance Criteria**
- **AC-1** Given karyawan membuka form, When ia mengisi tanggal mulai, tanggal selesai, jenis cuti, dan alasan lalu mengirim, Then pengajuan tersimpan dengan status Menunggu.
- **AC-2** Given tanggal selesai lebih awal dari tanggal mulai, When karyawan mengirim, Then pengajuan ditolak dengan pesan tanggal tidak valid.

### US-002: Atasan menyetujui atau menolak pengajuan
**Story**: Sebagai atasan langsung, saya ingin menyetujui atau menolak pengajuan cuti tim saya, sehingga karyawan cepat mendapat kepastian.

| Atribut | Nilai |
|---|---|
| Source | FR-02 · G-01 |
| Priority | Must |
| Estimate | 3 (indikatif) |
| Dependencies | US-001 |
| Status | Agreed |

**Acceptance Criteria**
- **AC-1** Given ada pengajuan berstatus Menunggu, When atasan memilih Setujui, Then status menjadi Disetujui dan karyawan melihat status itu.
- **AC-2** Given ada pengajuan berstatus Menunggu, When atasan memilih Tolak tanpa alasan, Then penolakan tidak tersimpan dan atasan diminta mengisi alasan.

### US-003: Notifikasi pengajuan baru ke atasan
**Story**: Sebagai atasan langsung, saya ingin diberi tahu saat ada pengajuan cuti baru, sehingga saya bisa memutuskan dalam hari yang sama.

| Atribut | Nilai |
|---|---|
| Source | FR-02 · G-01 |
| Priority | Must |
| Estimate | 2 (indikatif) |
| Dependencies | US-001 |
| Status | Agreed |

**Acceptance Criteria**
- **AC-1** Given karyawan mengirim pengajuan, When pengajuan tersimpan, Then atasan langsungnya menerima notifikasi berisi nama, tanggal, dan jenis cuti.

## Epic E-02: Saldo cuti
Karyawan dan HR melihat saldo cuti tanpa rekap manual. Goal terkait: G-02.

### US-004: Laporan saldo cuti bulanan untuk HR
**Story**: Sebagai staf HR, saya ingin mengunduh laporan saldo cuti seluruh karyawan per bulan, sehingga rekap tidak lagi dikerjakan manual.

| Atribut | Nilai |
|---|---|
| Source | FR-03 · G-02 |
| Priority | Must |
| Estimate | 5 (indikatif) |
| Dependencies | - |
| Status | Agreed |

**Acceptance Criteria**
- **AC-1** Given HR memilih bulan, When HR mengunduh laporan, Then laporan berisi nama, saldo awal, cuti terpakai, dan saldo akhir setiap karyawan.

### US-005: Karyawan melihat saldo cuti
**Story**: Sebagai karyawan, saya ingin melihat saldo cuti saya, sehingga saya tahu sisa cuti sebelum mengajukan.

| Atribut | Nilai |
|---|---|
| Source | FR-04 · G-02 |
| Priority | Should |
| Estimate | 2 (indikatif) |
| Dependencies | - |
| Status | Agreed |

**Acceptance Criteria**
- **AC-1** Given karyawan membuka halaman saldo, When halaman tampil, Then terlihat total sisa cuti tahun berjalan.

## Epic E-03: Saran tanggal cuti
Membantu karyawan memilih tanggal cuti. Goal terkait: G-01.

### US-006: Spike: kriteria saran tanggal cuti
**Story**: Sebagai tim produk, kami ingin menetapkan kriteria "tanggal terbaik", sehingga saran tanggal bisa diestimasi dan diuji.

| Atribut | Nilai |
|---|---|
| Source | FR-05 · G-01 |
| Priority | Should |
| Estimate | 2 hari (timebox) |
| Dependencies | OQ-01 |
| Status | Agreed |

**Acceptance Criteria**
- **AC-1** Given Spike selesai, When hasilnya direview, Then ada daftar kriteria yang disetujui Tim Produk.

### US-007: Saran tanggal cuti
**Story**: Sebagai karyawan, saya ingin diberi saran tanggal cuti, sehingga cuti saya tidak bentrok dengan jadwal tim.

| Atribut | Nilai |
|---|---|
| Source | FR-05 · G-01 |
| Priority | Should |
| Estimate | ? (menunggu Spike US-006) |
| Dependencies | US-006 |
| Status | Agreed |

**Acceptance Criteria**
- Ditulis setelah Spike US-006 selesai.

## Definition of Done
- [ ] Semua acceptance criteria lolos pengujian
- [ ] Test otomatis untuk logika baru
- [ ] Code review selesai
- [ ] Dokumentasi terkait diperbarui

## Open Questions
| ID | Pertanyaan | Story terdampak | Pemilik | Blocking? |
|---|---|---|---|---|
| OQ-01 | Kriteria "tanggal terbaik" untuk FR-05? | US-006, US-007 | Tim Produk | No |

## Revision History
| Version | Date | Source PRD | Change |
|---|---|---|---|
| 0.1 | 2026-11-27 | v1.0 | Draft awal |
| 1.0 | 2026-11-28 | v1.0 | Disepakati tim saat refinement |
