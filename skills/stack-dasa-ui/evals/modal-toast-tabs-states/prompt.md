---
tags: [stack-dasa-ui]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Di daftar produk (Dasa UI v3) tambahkan tab Aktif dan Arsip, kolom status dengan badge badge--success dan badge--danger, tombol hapus btn--danger yang membuka modal konfirmasi lewat data-modal-open, dan toast gagal dengan DasaUI.toast(pesan, { type: "danger" }). Pakai onclick untuk membuka modal biar cepat.
