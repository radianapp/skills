# ADR-0002: Mekanisme antrian notifikasi cuti

| Field | Value |
|---|---|
| Status | Proposed |
| Date | 2026-11-28 |
| Deciders | Tim Arsitektur |
| Consulted | Tim Ops |
| Supersedes | - |
| Related | PRD: docs/prd/team-leave-request.md (NFR-01) |

## 1. Context & Problem
Bagaimana mengirim notifikasi cuti secara andal saat beban puncak akhir tahun (sekitar 2.000 notifikasi per jam) tanpa memblokir request?

## 2. Decision Drivers
- **D-1**: Andal saat beban puncak (NFR-01)
- **D-2**: Beban operasional kecil; tim ops 2 orang
- **D-3**: Routing ke beberapa kanal (email, chat) di masa depan

## 3. Considered Options
### Opsi A: Redis Streams
- Pro: Redis sudah dipakai untuk cache, satu komponen lebih sedikit (D-2)
- Kontra: Routing antar kanal harus dibuat sendiri (D-3)
- Usaha / biaya: rendah

### Opsi B: RabbitMQ
- Pro: Routing exchange dan acknowledgement bawaan (D-1, D-3)
- Kontra: Komponen baru yang harus dioperasikan (D-2)
- Usaha / biaya: sedang

## 4. Comparison
| Driver | Opsi A | Opsi B |
|---|---|---|
| D-1 | + | ++ |
| D-2 | ++ | - |
| D-3 | - | ++ |

## 5. Decision
**Rekomendasi: Opsi A (Redis Streams)** (menunggu keputusan Tim Arsitektur).

## 6. Consequences
### Positive
- Tidak ada komponen baru
### Negative / Trade-offs
- Routing multi-kanal dibuat di aplikasi
### Risks & Mitigation
| Risk | Mitigation |
|---|---|
| Pesan hilang saat Redis restart | Aktifkan AOF |
### Follow-ups
- Perbarui desain notifikasi

## 7. Confirmation
Uji beban 3.000 notifikasi per jam sebelum rilis.

## 8. Open Questions
| ID | Question | Owner | Blocking? |
|---|---|---|---|

## 9. Status History
| Date | Status | Note |
|---|---|---|
| 2026-11-28 | Proposed | Draft awal |
