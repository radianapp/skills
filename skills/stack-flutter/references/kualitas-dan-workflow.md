# Flutter: Kualitas dan Workflow

## 8. Testing

### 8.1 Struktur Test Mirror

Test folder harus mirror `lib/`:
```
test/
├── features/
│   └── dashboard/
│       ├── application/
│       │   └── dashboard_provider_test.dart
│       └── presentation/
│           └── widgets/
│               └── power_toggle_button_test.dart
└── core/
    └── services/
        └── platform_channel_service_test.dart
```

### 8.2 Pattern Test

```dart
// test/features/dashboard/application/dashboard_provider_test.dart
import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:mocktail/mocktail.dart';

class MockPlatformChannelService extends Mock
    implements PlatformChannelService {}

void main() {
  group('SleepServiceNotifier', () {
    late MockPlatformChannelService mockService;
    late ProviderContainer container;

    setUp(() {
      mockService = MockPlatformChannelService();
      container = ProviderContainer(
        overrides: [
          platformChannelServiceProvider.overrideWithValue(mockService),
        ],
      );
    });

    tearDown(() => container.dispose());

    test('toggle mengubah isActive', () {
      // Arrange
      when(() => mockService.lockScreen())
          .thenAnswer((_) async => true);

      // Act
      container.read(sleepServiceProvider.notifier).toggle();

      // Assert
      expect(
        container.read(sleepServiceProvider).isActive,
        isTrue,
      );
    });
  });
}
```

### 8.3 Jalankan Test

```bash
# Semua test
flutter test

# File spesifik
flutter test test/features/dashboard/application/dashboard_provider_test.dart

# Dengan coverage
flutter test --coverage
```

### 8.4 Checklist Testing

- [ ] Setiap provider/notifier punya unit test
- [ ] Setiap widget kritis punya widget test
- [ ] Mock semua dependency external (MethodChannel, SharedPreferences)
- [ ] Test file mirror struktur `lib/`
- [ ] `flutter test` pass 100% sebelum commit

---

## 9. Error Handling

### 9.1 Result Pattern (Opsional untuk Logic Kompleks)

```dart
/// Sealed class untuk hasil operasi.
sealed class Result<T> {
  const Result();
}

class Success<T> extends Result<T> {
  const Success(this.data);
  final T data;
}

class Failure<T> extends Result<T> {
  const Failure(this.error, {this.stackTrace});
  final Object error;
  final StackTrace? stackTrace;
}
```

### 9.2 Aturan Error

- **DILARANG** catch generic `Exception` tanpa handling spesifik.
- `PlatformException` dari MethodChannel harus di-catch di service layer.
- UI layer hanya terima state (loading, error, success) — bukan exception.
- Log error dengan konteks: `debugPrint('lockScreen gagal: ${e.message}')`.

---

## 10. Dokumentasi Inline Wajib

### 10.1 Docstring Format (Dart)

```dart
/// TUJUAN: [Apa yang dilakukan class/fungsi ini dalam 1 kalimat]
///
/// ALUR:
///   1. [Langkah pertama]
///   2. [Langkah kedua]
///   3. [Return / output]
///
/// DIPANGGIL DARI: [screen / provider / service yang memanggil]
/// DEPENDENSI: [class/service yang dipakai]
```

### 10.2 Komentar Inline

- Komentar Bahasa Indonesia untuk logika bisnis.
- Komentar Bahasa Inggris untuk komentar teknis singkat.
- Tandai keputusan teknis:

```dart
// KEPUTUSAN TEKNIS: Menggunakan Accessibility Service bukan Device Admin
// ALASAN: Lebih mudah uninstall, tidak perlu izin admin perangkat
// ALTERNATIF: Device Admin — lebih reliable tapi UX uninstall buruk
```

### 10.3 Marker Standar

| Marker | Kapan dipakai |
|--------|--------------|
| `// ⚙️ KONFIGURASI:` | Perlu dikonfigurasi manual |
| `// ⚡ PERFORMA:` | Bisa jadi bottleneck |
| `// 🧪 TEST MANUAL:` | Harus diuji secara manual |
| `// 🚧 TODO:` | Belum production-ready |
| `// 🔒 SECURITY:` | Terkait keamanan/izin |

---

## 11. Performance Patterns

### 11.1 Widget Build Optimization

```dart
// ✅ BENAR — Const constructor, select spesifik
class MyWidget extends ConsumerWidget {
  const MyWidget({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    // Hanya rebuild jika isActive berubah
    final isActive = ref.watch(
      sleepServiceProvider.select((s) => s.isActive),
    );
    return const SizedBox(); // const jika child statis
  }
}
```

```dart
// ❌ SALAH — Watch seluruh state, rebuild berlebihan
class MyWidget extends ConsumerWidget {
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final state = ref.watch(sleepServiceProvider); // Semua field
    return SizedBox(); // Tidak const
  }
}
```

### 11.2 Aturan Performance

- `ref.watch` dengan `.select()` untuk field yang dibutuhkan saja.
- `const` constructor di semua tempat yang memungkinkan.
- Hindari rebuild: extract widget statis ke `const` widget terpisah.
- `ListView.builder` (lazy) bukan `ListView` (eager) untuk list panjang.
- Image: gunakan caching (`cached_network_image`) untuk gambar network.

---

## 12. Dependency Management

### 12.1 Tambah Package

```bash
# Tambah dependency
flutter pub add <package_name>

# Tambah dev dependency
flutter pub add --dev <package_name>

# Update semua
flutter pub upgrade
```

### 12.2 Aturan Dependency

- Setiap dependency harus punya alasan jelas di `pubspec.yaml` (komentar).
- Hindari package yang tidak actively maintained (< 6 bulan update).
- Pin major version: `flutter_riverpod: ^2.0.0`.
- Jalankan `flutter pub outdated` secara berkala.

---

## 13. Git & Commit Convention

### 13.1 Format Commit

```
<type>(<scope>): <deskripsi singkat>

- <detail perubahan 1>
- <detail perubahan 2>
```

| Type | Kapan |
|------|-------|
| `feat` | Fitur baru |
| `fix` | Perbaikan bug |
| `refactor` | Refactor tanpa ubah behavior |
| `test` | Tambah/ubah test |
| `docs` | Dokumentasi |
| `chore` | Setup, config, CI/CD |
| `style` | Formatting, lint fix |

### 13.2 Aturan Commit

- Satu commit = satu niat, bisa diceritakan 1 kalimat.
- Refactor TIDAK dicampur perubahan perilaku.
- Test selalu di commit yang sama dengan kode yang ditest.

---

## 14. Quality Gate Checklist (Pre-Commit)

```text
[ ] 1. `flutter analyze` → 0 error, 0 warning
[ ] 2. `flutter test` → semua pass
[ ] 3. Setiap file baru punya docstring
[ ] 4. Tidak ada magic number/color — pakai constants
[ ] 5. Provider punya unit test
[ ] 6. Widget kritis punya widget test
[ ] 7. Const constructor di semua tempat yang bisa
[ ] 8. Satu file = satu class utama
[ ] 9. Nama file dan class sesuai konvensi (Bagian 2.3)
[ ] 10. Commit message sesuai format (Bagian 13.1)
```

---

## 15. Workflow: Membuat Fitur Baru

### Langkah 1 — Brief
```text
FITUR: [nama fitur]
TUJUAN: [apa yang ingin dicapai]
SCREEN: [screen mana yang terpengaruh]
CONSTRAINT: [batasan teknis, deadline, dll]
```

### Langkah 2 — Rencana Implementasi
AI wajib tampilkan rencana:
1. File apa yang perlu dibuat/diubah
2. Provider/state apa yang diperlukan
3. Widget apa yang perlu dibangun
4. Test apa yang perlu ditulis
5. Risiko / side effect ke fitur lain

### Langkah 3 — Coding (urutan)
1. **State/Model** → `xxx_state.dart`, `xxx_model.dart`
2. **Repository/Service** → `xxx_repository.dart`
3. **Provider** → `xxx_provider.dart`
4. **Widget** → `xxx_widget.dart` (per file)
5. **Screen** → `xxx_screen.dart` (compose widget)
6. **Test** → `xxx_test.dart`
7. **Route** → update `app_router.dart`

### Langkah 4 — Quality Gate
Jalankan checklist Section 14.

### Langkah 5 — Commit
```bash
git add .
git commit -m "feat(<scope>): <deskripsi>

- Tambah <komponen A>
- Tambah test untuk <komponen B>"
```

---

## 16. CI/CD (GitHub Actions)

### Workflow Standar

```yaml
# .github/workflows/ci.yml
name: CI
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: subosito/flutter-action@v2
        with:
          flutter-version: '3.47.2'
          channel: 'stable'
      - run: flutter pub get
      - run: flutter analyze
      - run: flutter test --coverage
      - run: flutter build apk --debug
```

---

## Referensi Cepat

| Kebutuhan | Tool/Package |
|-----------|-------------|
| State management | `flutter_riverpod` |
| Routing | `go_router` |
| Local storage | `shared_preferences` |
| Permission | `permission_handler` |
| Notification | `flutter_local_notifications` |
| Animation | `lottie` |
| Testing mock | `mocktail` |
| Ads (nanti) | `google_mobile_ads` |
| IAP (nanti) | `in_app_purchase` |

---

## Kalau AI Tidak Yakin

- Konteks bisnis fitur tidak jelas → **tanya dulu, jangan asumsi**.
- Dampak perubahan ke fitur lain tidak pasti → **sebutkan risikonya**.
- Tidak ada best practice baku → **berikan 2–3 opsi dengan trade-off**.
- Widget terlalu besar → **pecah dulu, tanya kemudian**.

---

*Skill ini dirancang untuk stack: Flutter 3.x + Riverpod + GoRouter + Android Accessibility Service. Sesuaikan jika stack berbeda.*
