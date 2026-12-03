# Flutter: Kualitas dan Workflow

## 8. Testing

### 8.1 Struktur Test Mirror

Test folder harus mirror `lib/`:
```
test/
├── features/
│   └── settings/
│       ├── application/
│       │   └── notification_settings_provider_test.dart
│       └── presentation/
│           └── widgets/
│               └── notification_switch_test.dart
└── core/
    └── services/
        └── platform_channel_service_test.dart
```

### 8.2 Pattern Test

```dart
// test/features/settings/application/notification_settings_provider_test.dart
import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:mocktail/mocktail.dart';

class MockLocalStorageService extends Mock implements LocalStorageService {}

void main() {
  group('NotificationSettingsNotifier', () {
    late MockLocalStorageService mockStorage;
    late ProviderContainer container;

    setUp(() {
      mockStorage = MockLocalStorageService();
      container = ProviderContainer(
        overrides: [
          localStorageServiceProvider.overrideWithValue(mockStorage),
        ],
      );
    });

    tearDown(() => container.dispose());

    test('setEnabled mengubah enabled', () {
      // Arrange: state awal tidak aktif
      // Act
      container.read(notificationSettingsProvider.notifier).setEnabled(true);

      // Assert
      expect(container.read(notificationSettingsProvider).enabled, isTrue);
    });
  });
}
```

### 8.3 Jalankan Test

```bash
# Semua test
flutter test

# File spesifik
flutter test test/features/settings/application/notification_settings_provider_test.dart

# Dengan coverage
flutter test --coverage
```

### 8.4 Checklist Testing

- [ ] Setiap provider/notifier punya unit test
- [ ] Setiap widget kritis punya widget test
- [ ] Mock semua dependency external (MethodChannel, SharedPreferences)
- [ ] Test file mirror struktur `lib/`
- [ ] `flutter test` pass 100% sebelum commit
- [ ] Test tidak memanggil jaringan, disk, atau channel sungguhan; semuanya di-override atau di-mock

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
- Log error dengan konteks (nama operasi dan kode), tanpa token, kredensial, atau data pribadi:
  `debugPrint('batteryLevel gagal: ${e.code}')`.
- Jangan menelan error diam-diam (`catch (_) {}`) kecuali ada komentar alasan.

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
// KEPUTUSAN TEKNIS: Menyimpan preferensi dengan shared_preferences, bukan database lokal
// ALASAN: Hanya beberapa nilai sederhana, tanpa relasi atau query
// ALTERNATIF: Drift/Isar — layak bila data bertambah banyak dan perlu query
```

### 10.3 Marker Standar

| Marker | Kapan dipakai |
|--------|--------------|
| `// ⚙️ KONFIGURASI:` | Perlu dikonfigurasi manual |
| `// ⚡ PERFORMA:` | Bisa jadi bottleneck |
| `// 🧪 TEST MANUAL:` | Harus diuji secara manual |
| `// 🚧 TODO:` | Belum production-ready |
| `// 🔒 SECURITY:` | Terkait keamanan/izin |

Marker emoji adalah opsi. Bila proyek melarang emoji di kode atau punya marker sendiri, pakai teks
(`// SECURITY:`) atau ikuti proyek.

---

## 11. Performance Patterns

### 11.1 Widget Build Optimization

```dart
// ✅ BENAR — Const constructor, select spesifik
class MyWidget extends ConsumerWidget {
  const MyWidget({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    // Hanya rebuild jika enabled berubah
    final isActive = ref.watch(
      notificationSettingsProvider.select((s) => s.enabled),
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
    final state = ref.watch(notificationSettingsProvider); // Semua field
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
- Gunakan constraint caret pada versi mayor yang dipakai proyek (mis. `flutter_riverpod: ^3.0.0`);
  jangan menaikkan versi mayor dalam commit fitur. Naik mayor = commit tersendiri dengan baca changelog.
- Pastikan `pubspec.lock` ikut di-commit untuk aplikasi (bukan untuk package).
- Jalankan `flutter pub outdated` secara berkala.
- Package tanpa pembaruan lama bukan otomatis ditolak (paket "selesai" seperti go_router stabil
  dipakai luas); nilai juga maintainer, issue terbuka, dan alternatifnya, lalu tulis alasannya.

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
[ ] 1. `flutter analyze` → 0 error, 0 warning (tidak bisa dijalankan? tulis alasannya, jangan klaim lulus)
[ ] 2. `flutter test` → semua pass (sama: laporkan bila tidak dijalankan)
[ ] 3. Setiap file baru punya docstring (atau sesuai aturan dokumentasi proyek)
[ ] 4. Tidak ada magic number/color — pakai constants
[ ] 5. Provider punya unit test
[ ] 6. Widget kritis punya widget test
[ ] 7. Const constructor di semua tempat yang bisa
[ ] 8. Satu file = satu class utama
[ ] 9. Nama file dan class sesuai konvensi (Bagian 2.3)
[ ] 10. Commit message sesuai format (Bagian 13.1)
[ ] 11. Tidak ada rahasia/keystore/.env di perubahan (Bagian 17)
[ ] 12. `python3 scripts/flutter_check.py lib` → 0 ERROR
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
Stage hanya file yang berubah karena fitur (`git add <path>`), jangan `git add .` buta: periksa
`git status` agar rahasia, keystore, atau file build tidak ikut. Commit hanya bila user memintanya.

```bash
git add <file yang diubah>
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
permissions:
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: subosito/flutter-action@v2
        with:
          channel: stable
          flutter-version-file: pubspec.yaml   # versi mengikuti proyek
          cache: true
      - run: flutter pub get
      - run: flutter analyze
      - run: flutter test --coverage
      - run: flutter build apk --debug
```

Aturan CI:

- Jangan menulis nomor versi Flutter dari ingatan. `flutter-version-file` membaca batas SDK dari
  `pubspec.yaml`; atau pin versi yang **terverifikasi** dan dipakai tim.
- `permissions: contents: read` sebagai default minimal. Tambah izin hanya bila job membutuhkannya.
- Rahasia (keystore, kunci API) disimpan di secrets CI, bukan di repo, dan tidak dicetak ke log.
- `flutter build apk --debug` hanya memeriksa kompilasi. Build rilis dan penandatanganan dikerjakan
  di pipeline terpisah dengan secrets.
- Contoh ini belum dijalankan terhadap repositori nyata; sesuaikan dengan proyek.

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
| Secure storage | `flutter_secure_storage` |

---

## 17. Keamanan

### 17.1 Rahasia dan file sensitif

- **Tidak di-commit:** `.env`, `key.properties`, `*.jks`, `*.keystore`, file sertifikat/provisioning, dan
  `google-services.json` / `GoogleService-Info.plist` yang berisi kunci tak terbatas. Pastikan `.gitignore`
  memuatnya. Bila terlanjur ter-commit: hentikan, laporkan ke user, kunci dianggap bocor dan harus
  diganti; menghapus file dari commit baru tidak menghapus riwayat.
- **Tidak ditulis di kode:** `const apiKey = '...'` di `lib/` ditolak. Gunakan
  `String.fromEnvironment('API_KEY')` dengan `--dart-define` atau `--dart-define-from-file=<file yang di-gitignore>`.
- **Tidak dicetak:** jangan `print`/`debugPrint` token, header Authorization, atau isi `.env`.
  Saat melapor, sebut nama file dan jumlah temuan, bukan nilainya.
- **Batas nyata:** nilai `--dart-define` ikut terkompilasi ke aplikasi dan dapat diekstrak. Rahasia
  yang tidak boleh bocor (kunci server, kredensial database) tidak boleh ada di aplikasi mobile sama sekali;
  taruh di backend.
- Token pengguna disimpan di secure storage (`flutter_secure_storage`), bukan `shared_preferences`.

### 17.2 Input tak tepercaya

- Hasil platform channel, deep link, intent, QR code, dan respons jaringan divalidasi tipe,
  rentang, dan panjangnya sebelum dipakai.
- Jangan membangun path file, URL, atau query dari input tanpa validasi.
- WebView: nonaktifkan JavaScript bila tidak dibutuhkan dan batasi domain yang boleh dimuat.
- Jaringan: HTTPS; jangan menonaktifkan validasi sertifikat (`badCertificateCallback => true`).

### 17.3 Dependensi dan rilis

- Tinjau dependensi baru: maintainer, tanggal rilis, jumlah issue, lisensi, izin Android/iOS yang
  ia minta di manifest.
- Jalankan `flutter pub outdated` dan baca changelog sebelum menaikkan versi.
- Izin Android/iOS minimal: tambahkan hanya yang dipakai dan jelaskan alasannya.
- Build rilis memakai penandatanganan dari secrets CI atau mesin rilis, tidak dari repo.

---

## Kalau AI Tidak Yakin

- Konteks bisnis fitur tidak jelas → **tanya dulu lewat `agent-ask-human`, jangan asumsi**.
- Dampak perubahan ke fitur lain tidak pasti → **sebutkan risikonya**.
- Tidak ada best practice baku → **berikan 2–3 opsi dengan trade-off dan satu rekomendasi**.
- Widget terlalu besar → **pecah dulu, lalu jelaskan**.
- Proyek memakai stack berbeda dari default (Bloc, Provider, router lain) → **ikuti stack proyek**.
