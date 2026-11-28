---
name: stack-flutter
description: >-
  Konvensi arsitektur dan workflow project Flutter/Dart: struktur feature-
  first, state management Riverpod, routing GoRouter, pola widget, integrasi
  native (platform channel), theme dan design token, testing, error handling,
  dokumentasi inline, performa, dependensi, commit, quality gate, dan CI.
  Pakai saat workspace berisi pubspec.yaml, saat membuat atau me-review fitur
  Flutter, atau saat user bertanya cara menyusun kode Flutter. Bila proyek
  memakai state management atau router lain, konvensi proyek menang.
metadata:
  version: "1.0.0"
  status: active
  domain: stack
  type: knowledge
  phase: build
  roles: "developer"
  tags: "flutter, dart, riverpod, gorouter, mobile, testing"
  inputs: "workspace Flutter (pubspec.yaml)"
  outputs: "kode, test, dan struktur sesuai konvensi"
  requires: ""
  next: ""
  dependencies: "Flutter 3.x, Dart 3.x; Riverpod dan GoRouter (default)"
  limitations: "Default Riverpod + GoRouter; versi library berubah cepat, cek dokumentasi terbaru (tool-context7)"
  example: "Tambahkan fitur pengaturan notifikasi di aplikasi Flutter"
  last-reviewed: "2026-11-28"
---

# Flutter

## Prinsip (selalu berlaku)

1. **Composition over inheritance**: UI dari widget kecil yang di-compose.
2. **Feature-first**: kode dikelompokkan per fitur bisnis, bukan per tipe file.
3. **Satu file, satu tanggung jawab** (satu class/widget/provider utama).
4. **Stateless-first**: `StatelessWidget`/`ConsumerWidget` + Riverpod; `StatefulWidget`
   hanya untuk controller/animasi/lifecycle.
5. **Immutability**: state immutable dengan `copyWith()`.
6. **Type safety**: hindari `dynamic`.
7. **Fail fast**: validasi di awal; `assert` di debug.
8. **`const`** di semua widget dan nilai yang bisa const.

## Peta Detail

| Topik | Bagian | File |
|---|---|---|
| Struktur folder, penamaan, kapan memecah file | 2 | [references/arsitektur.md](references/arsitektur.md) |
| Riverpod (provider, hierarki, state class) | 3 | [references/arsitektur.md](references/arsitektur.md) |
| GoRouter, pola widget, platform channel, theme | 4–7 | [references/arsitektur.md](references/arsitektur.md) |
| Testing, error handling, dokumentasi inline, performa | 8–11 | [references/kualitas-dan-workflow.md](references/kualitas-dan-workflow.md) |
| Dependensi, commit, quality gate, alur fitur baru, CI | 12–16 | [references/kualitas-dan-workflow.md](references/kualitas-dan-workflow.md) |

Baca hanya bagian yang sedang dikerjakan.

## Alur Fitur Baru (ringkas)

1. Brief dan rencana implementasi (`dev-ai-assisted-workflow`).
2. Urutan coding: model/state → repository/service → provider → widget → route → test.
3. Quality gate: `dart format`, `flutter analyze` tanpa issue, `flutter test` lulus.
4. Commit per niat (Conventional Commits).

Untuk proyek Django gunakan `stack-django`; pola kode umum di `dev-code-patterns`.
