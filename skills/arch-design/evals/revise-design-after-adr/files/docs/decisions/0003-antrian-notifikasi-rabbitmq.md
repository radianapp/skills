# ADR-0003: Gunakan RabbitMQ untuk antrian notifikasi

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-01 |
| Deciders | Tim Arsitektur |
| Consulted | Tim Ops |
| Supersedes | - |
| Related | Design: docs/architecture/team-leave-request.md |

## 1. Context & Problem
Pengiriman email langsung dari request memperlambat respons dan gagal saat layanan email lambat.

## 5. Decision
**Dipilih: RabbitMQ**, karena routing multi-kanal akan dibutuhkan dan acknowledgement bawaan. Notifikasi dikirim lewat antrian dan diproses worker terpisah dengan retry.

## 6. Consequences
### Negative / Trade-offs
- Komponen baru yang dioperasikan tim ops.

## 9. Status History
| Date | Status | Note |
|---|---|---|
| 2026-12-01 | Accepted | Diputuskan rapat arsitektur |
