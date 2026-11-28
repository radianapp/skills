# PRD: Pengajuan Cuti Karyawan

| Field | Value |
|---|---|
| Version | 0.1 |
| Status | Draft |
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
- Persetujuan dua level: atasan langsung lalu manajer departemen
- Integrasi saldo cuti ke payroll
### Out of Scope (this version)
- Aplikasi mobile native

## 6. Key User Scenarios
1. Sebagai karyawan, saat ingin cuti, saya mengisi form sehingga atasan langsung mendapat permintaan persetujuan.

## 7. Functional Requirements
| ID | Requirement | Priority | Goal | Notes |
|---|---|---|---|---|
| FR-01 | Sistem harus menyediakan form pengajuan cuti dengan tanggal, jenis cuti, dan alasan. | Must | G-01 | |
| FR-02 | Sistem harus meneruskan pengajuan ke atasan langsung, lalu ke manajer departemen. | Must | G-01 | Dua level |
| FR-03 | Sistem harus mengirim saldo cuti terpakai ke payroll setiap akhir bulan. | Must | G-02 | |
| FR-04 | Sistem harus menampilkan saldo cuti terkini ke karyawan. | Should | G-02 | |

## 8. Non-Functional Requirements
| ID | Category | Requirement (measurable) |
|---|---|---|
| NFR-01 | Availability | 99,5% pada jam kerja |

## 9. Assumptions & Constraints
- **Assumption**: Data atasan langsung tersedia di master karyawan.

## 10. Dependencies
Data master karyawan (HR), sistem payroll.

## 11. Risks
| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Atasan lambat merespons | Medium | Medium | Pengingat otomatis setelah 1 hari |

## 12. Open Questions
| ID | Question | Owner | Needed by | Blocking? |
|---|---|---|---|---|
| OQ-01 | Apakah approval dua level wajib untuk semua jenis cuti? | Head of HR | 2026-11-27 | Yes |

## 13. Revision History
| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-20 | Tim Produk | Initial draft |

## Lampiran: Alur

![Alur dokumen produk](img/alur.svg)
