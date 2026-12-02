---
tags: [dev-ai-cli-integration]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Saya punya skill dan test case-nya dijalankan lewat skrip Python yang memanggil `claude plugin eval`. Hasilnya beda-beda di laptop saya dan di laptop rekan: skor 13/13 di saya, 10/13 di dia. Konfigurasi proyek ada di skill.config.yaml. Kenapa bisa begitu dan apa yang sebaiknya saya ubah? Tidak perlu menulis kode panjang, cukup rencana dan contoh perubahan config.
