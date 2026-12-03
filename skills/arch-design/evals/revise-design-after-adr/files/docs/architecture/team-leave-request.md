# Architecture Design: Pengajuan Cuti Karyawan

| Field | Value |
|---|---|
| Version | 1.0 |
| Status | Approved |
| Date | 2026-11-29 |
| Author | Tim Arsitektur |
| Source PRD | docs/prd/team-leave-request.md (v1.0) |
| Related ADRs | ADR-0001, ADR-0002 |

## 1. Overview
Aplikasi web internal untuk pengajuan dan persetujuan cuti satu level. Login lewat SSO perusahaan (ADR-0002), data di PostgreSQL (ADR-0001), notifikasi email ke atasan. Level C4: Context dan Container, karena ada beberapa unit deploy dan dua sistem eksternal.

## 2. Context Diagram
```mermaid
graph LR
  emp([Karyawan]) --> app[Aplikasi Cuti]
  mgr([Atasan langsung]) --> app
  hr([Staf HR]) --> app
  app --> sso[(SSO Perusahaan)]
  app --> mail[(Layanan Email)]
```

## 3. Container Diagram
```mermaid
graph LR
  web[Web App] -->|HTTPS| api[API]
  api -->|SQL| db[(PostgreSQL)]
  api -->|OIDC| sso[(SSO Perusahaan)]
  api -->|SMTP| mail[(Layanan Email)]
```

| Container | Tanggung jawab | Teknologi | FR/NFR |
|---|---|---|---|
| Web App | Form dan dasbor | Sesuai konvensi project | FR-01, FR-04 |
| API | Aturan bisnis cuti | Sesuai konvensi project | FR-01..FR-04 |
| PostgreSQL | Data cuti dan saldo | PostgreSQL (ADR-0001) | NFR-01 |

## 4. Component Diagram
_N/A: modul belum kompleks._

## 5. Data Model
```mermaid
erDiagram
  EMPLOYEE ||--o{ LEAVE_REQUEST : submits
  EMPLOYEE ||--|| LEAVE_BALANCE : has
```

| Entitas | Pemilik | PII | Retensi | Catatan |
|---|---|---|---|---|
| LEAVE_REQUEST | API | Ya (alasan cuti) | 5 tahun | |
| LEAVE_BALANCE | API | Tidak | Selama karyawan aktif | |

## 6. Integrations & API Contracts
| Interface | Arah | Gaya | Auth | Tujuan | FR |
|---|---|---|---|---|---|
| SSO | Keluar | OIDC | - | Login | - |
| Email | Keluar | SMTP, dikirim langsung dari request | Kredensial layanan | Notifikasi atasan | FR-02 |

## 7. NFR Mapping
| NFR | Mekanisme | Komponen | Verifikasi |
|---|---|---|---|
| NFR-01 | Dua instance API di belakang load balancer | API | Monitoring uptime jam kerja |

## 8. Cross-Cutting Concerns
### Security
Otorisasi per peran (karyawan, atasan, HR).
### Observability
Log terstruktur per request.
### Error Handling
Kegagalan kirim email dicatat di log.
### Deployment, Migration & Rollback
Deploy bertahap; migrasi expand → contract.

## 9. Decisions
| Keputusan | Status | ADR |
|---|---|---|
| Database utama | Accepted | ADR-0001 |
| Login lewat SSO | Accepted | ADR-0002 |
| Mekanisme pengiriman notifikasi | Kandidat ADR | - |

## 10. Risks & Open Questions
| ID | Risiko / Pertanyaan | Pemilik | Mitigasi / Needed by |
|---|---|---|---|
| R-01 | Email gagal saat layanan email lambat dan memperlambat request | Tim Arsitektur | Tunggu ADR notifikasi |

## 11. Revision History
| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-28 | Tim Arsitektur | Draft awal |
| 1.0 | 2026-11-29 | Tim Arsitektur | Approved |
