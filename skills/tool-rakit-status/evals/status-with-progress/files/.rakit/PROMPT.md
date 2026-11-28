# W-001: Form pengajuan cuti

allowed_paths: [apps/leave/]
forbidden_paths: [config/settings/production.py, .env]

## Acceptance Criteria
- AC1 Given karyawan login, When mengisi tanggal mulai dan selesai yang valid, Then pengajuan tersimpan berstatus Menunggu.
- AC2 Given tanggal selesai sebelum tanggal mulai, When pengajuan dikirim, Then muncul pesan "Tanggal selesai tidak valid".
- AC3 Given pengajuan melebihi batas maksimal hari cuti sesuai kebijakan HR, When dikirim, Then pengajuan ditolak dengan pesan yang jelas.
