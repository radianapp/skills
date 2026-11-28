# ADR-0002: Gunakan RabbitMQ untuk antrian notifikasi

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-10-05 |
| Deciders | Tim Arsitektur |
| Consulted | - |
| Supersedes | - |
| Related | - |

## 1. Context & Problem
Notifikasi cuti perlu dikirim andal tanpa memblokir request.

## 5. Decision
**Dipilih: RabbitMQ**, karena routing fleksibel dan dukungan acknowledgement.

## 9. Status History
| Date | Status | Note |
|---|---|---|
| 2026-10-05 | Accepted | - |
