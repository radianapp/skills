---
id: mem-2026-11-28-db-staging-port
scope: proyek
scope_id: nama-proyek
kind: keputusan            # fakta | keputusan | preferensi | handoff | episode
status: pending            # pending | approved | rejected | retired
source: {by: user, session: "id-sesi", ref: "kutipan singkat pesan user atau path artefak"}
confidence: tinggi         # tinggi (dinyatakan user) | sedang | rendah (disimpulkan)
created: 2026-11-28
expires: 2027-02-28        # wajib untuk fakta yang bisa berubah; kosongkan bila permanen
supersedes: ""             # id catatan yang digantikan
tags: [database, staging]
---

PostgreSQL di lingkungan staging memakai port 5433 (bukan 5432) sejak 2026-11-28.
Nilai kredensial tidak disimpan di sini; lihat vault.
