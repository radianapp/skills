# PRD: Pengajuan Cuti Karyawan

| Field | Value |
|---|---|
| Version | 1.0 |
| Status | Approved |
| Depth | Full |
| Date | 2026-11-20 |
| Author | Tim Produk |
| Approver(s) | Head of HR |
| Related | Catatan interview HR 2026-11-12 |

## 1. Background & Problem
Pengajuan cuti masih lewat formulir kertas dan chat. HR menghabiskan ~2 hari per bulan merekap saldo cuti, dan 1 dari 5 pengajuan tercecer atau terlambat disetujui.

## 2. Goals & Non-Goals
### Goals
- **G-01**: Mempercepat proses persetujuan cuti.
- **G-02**: Mengurangi waktu rekap saldo cuti oleh HR.
### Non-Goals
- Mengelola lembur dan absensi harian.

## 3. Success Metrics
| ID | Metric | Goal | Baseline | Target | Timeframe | Data source |
|---|---|---|---|---|---|---|
| M-01 | Median waktu pengajuan sampai disetujui | G-01 | 3 hari kerja | ≤ 1 hari kerja | 60 hari setelah rilis | Log aplikasi |
| M-02 | Waktu rekap saldo cuti per bulan | G-02 | 2 hari | ≤ 2 jam | 60 hari setelah rilis | Laporan HR |

**Guardrails**: tidak ada pengajuan yang hilang (0 kasus).

## 4. Users & Personas
Karyawan (mengajukan), atasan langsung dan manajer departemen (menyetujui), staf HR (rekap).

## 5. Scope
### In Scope
- Form pengajuan cuti online
- Persetujuan satu level oleh atasan langsung
### Out of Scope (this version)
- Aplikasi mobile native
- Integrasi saldo cuti ke payroll (v2)

## 6. Key User Scenarios
1. Sebagai karyawan, saat ingin cuti, saya mengisi form sehingga atasan langsung mendapat permintaan persetujuan.

## 7. Functional Requirements
| ID | Requirement | Priority | Goal | Notes |
|---|---|---|---|---|
| FR-01 | Sistem harus menyediakan form pengajuan cuti dengan tanggal, jenis cuti, dan alasan. | Must | G-01 | |
| FR-02 | Sistem harus meneruskan pengajuan ke atasan langsung untuk disetujui atau ditolak. | Must | G-01 | Satu level |
| FR-03 | Sistem harus menyediakan laporan saldo cuti seluruh karyawan per bulan untuk HR, dapat diunduh. | Must | G-02 | |
| FR-04 | Sistem harus menampilkan saldo cuti terkini ke karyawan. | Should | G-02 | |
| FR-05 | Sistem harus pintar menyarankan tanggal cuti terbaik bagi karyawan. | Should | G-01 | Perlu definisi "terbaik" |

## 8. Non-Functional Requirements
| ID | Category | Requirement (measurable) |
|---|---|---|
| NFR-01 | Availability | 99,5% pada jam kerja |

## 9. Assumptions & Constraints
- **Assumption**: Data atasan langsung tersedia di master karyawan.

## 10. Dependencies
Data master karyawan (HR).

## 11. Risks
| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Atasan lambat merespons | Medium | Medium | Pengingat otomatis setelah 1 hari |

## 12. Open Questions
| ID | Question | Owner | Needed by | Blocking? |
|---|---|---|---|---|
| OQ-01 | Kriteria "tanggal terbaik" untuk FR-05? | Tim Produk | 2026-12-15 | No |

## 13. Revision History
| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-20 | Tim Produk | Initial draft |
| 0.2 | 2026-11-25 | Tim Produk | Approval satu level; payroll ke v2; tambah FR-05 |
| 1.0 | 2026-11-27 | Head of HR | Approved |
