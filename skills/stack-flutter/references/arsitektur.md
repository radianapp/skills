# Flutter: Arsitektur

## 2. Struktur Project

### 2.1 Layout Direktori (Feature-First)

```
project_root/
├── lib/
│   ├── main.dart                    # Entry point — hanya bootstrap
│   ├── app.dart                     # MaterialApp, routing, theme
│   ├── core/                        # Shared utilities (bukan fitur)
│   │   ├── constants/
│   │   │   ├── app_colors.dart      # 1 file = 1 concern
│   │   │   ├── app_strings.dart
│   │   │   ├── app_sizes.dart
│   │   │   └── app_durations.dart
│   │   ├── theme/
│   │   │   ├── app_theme.dart       # ThemeData builder
│   │   │   └── app_text_styles.dart
│   │   ├── router/
│   │   │   └── app_router.dart      # GoRouter config
│   │   ├── services/                # Platform-level services
│   │   │   ├── platform_channel_service.dart
│   │   │   └── local_storage_service.dart
│   │   ├── providers/               # Core-level providers
│   │   │   └── shared_providers.dart
│   │   └── utils/
│   │       ├── permissions_helper.dart
│   │       └── logger.dart
│   ├── features/                    # Satu folder per fitur bisnis
│   │   └── <nama_fitur>/
│   │       ├── presentation/        # UI layer
│   │       │   ├── screens/         # 1 file per screen
│   │       │   │   └── xxx_screen.dart
│   │       │   └── widgets/         # 1 file per widget
│   │       │       ├── xxx_header.dart
│   │       │       └── xxx_button.dart
│   │       ├── application/         # Business logic (providers)
│   │       │   ├── xxx_provider.dart
│   │       │   └── xxx_state.dart
│   │       ├── data/                # Data layer
│   │       │   ├── repositories/
│   │       │   │   └── xxx_repository.dart
│   │       │   ├── data_sources/
│   │       │   │   └── xxx_local_data_source.dart
│   │       │   └── models/
│   │       │       └── xxx_model.dart
│   │       └── domain/              # Domain layer (opsional, untuk logic kompleks)
│   │           ├── entities/
│   │           │   └── xxx_entity.dart
│   │           └── use_cases/
│   │               └── xxx_use_case.dart
│   └── shared/                      # Widget dan utility lintas fitur
│       ├── widgets/                  # 1 file per widget
│       │   ├── app_scaffold.dart
│       │   ├── loading_indicator.dart
│       │   └── error_display.dart
│       └── extensions/
│           ├── context_extensions.dart
│           └── string_extensions.dart
├── test/                            # Mirror struktur lib/
│   ├── core/
│   ├── features/
│   │   └── <nama_fitur>/
│   │       ├── presentation/
│   │       ├── application/
│   │       └── data/
│   └── helpers/
│       └── test_helpers.dart
├── integration_test/
├── assets/
│   ├── images/
│   ├── icons/
│   └── animations/                  # Lottie/Rive
├── .github/
│   └── workflows/
│       └── ci.yml                   # GitHub Actions
├── pubspec.yaml
├── analysis_options.yaml
├── TASKS.md
├── CHANGELOG.md
└── README.md
```

### 2.2 Kapan Memecah File

**Aturan:** Satu file = satu class/widget/provider utama. Pecah file jika:

- File sudah > 150 baris
- Ada lebih dari 1 public class/widget
- Widget memiliki sub-komponen yang berdiri sendiri

**Contoh benar:**
```
features/dashboard/presentation/widgets/
├── summary_card.dart              # Kartu ringkasan utama
├── summary_card_animation.dart    # Animasi terpisah
├── status_indicator.dart          # Indikator status
└── empty_state_view.dart          # Tampilan data kosong
```

**Contoh salah:**
```
features/dashboard/presentation/widgets/
└── dashboard_widgets.dart         # ❌ Semua widget digabung
```

Angka 150 dan 80 baris di bagian ini adalah **panduan default**. Bila proyek punya batas sendiri
(`AGENTS.md`, lint), ikuti batas proyek. `scripts/flutter_check.py` memakai 150 baris; ubah dengan
`--max-lines`.

### 2.3 Penamaan File & Class

| Jenis | Konvensi File | Konvensi Class |
|-------|--------------|----------------|
| Screen | `xxx_screen.dart` | `XxxScreen` |
| Widget | `xxx_widget.dart` atau deskriptif | `XxxWidget` / `XxxButton` |
| Provider | `xxx_provider.dart` | `xxxProvider` (camelCase) |
| State | `xxx_state.dart` | `XxxState` |
| Repository | `xxx_repository.dart` | `XxxRepository` |
| Model | `xxx_model.dart` | `XxxModel` |
| Service | `xxx_service.dart` | `XxxService` |
| Extension | `xxx_extensions.dart` | `XxxExtension` |

---

## 3. State Management (Riverpod)

### 3.1 Aturan Provider

```dart
// ✅ BENAR — Notifier di file terpisah, dengan dokumentasi
/// Provider untuk mengelola pengaturan notifikasi.
///
/// TUJUAN: Menyimpan dan mengubah preferensi notifikasi pengguna.
/// DEPENDENSI: [LocalStorageService]
final notificationSettingsProvider =
    NotifierProvider<NotificationSettingsNotifier, NotificationSettingsState>(
  NotificationSettingsNotifier.new,
);

class NotificationSettingsNotifier extends Notifier<NotificationSettingsState> {
  @override
  NotificationSettingsState build() => const NotificationSettingsState();

  void setEnabled(bool value) => state = state.copyWith(enabled: value);
}
```

```dart
// ❌ SALAH — Logic bisnis langsung di provider, dan StateProvider yang legacy
// (di Riverpod 3.x harus diimpor dari package:flutter_riverpod/legacy.dart)
final myProvider = StateProvider<bool>((ref) {
  return someComplexLogic();
});
```

Catatan versi: aturan di atas untuk Riverpod 3.x. Di Riverpod 2.x `NotifierProvider` juga tersedia
(sejak 2.0), sedangkan `StateProvider` masih di import utama. Proyek yang sudah memakai `StateNotifier`
atau `StateProvider` tidak perlu dimigrasi dalam fitur yang tidak berkaitan; migrasi dikerjakan sebagai
commit `refactor` tersendiri.

### 3.2 Hierarchy Provider

| Jenis | Kapan Dipakai |
|-------|--------------|
| `Provider` | Nilai yang tidak berubah / computed |
| `FutureProvider` | Data async sekali baca |
| `StreamProvider` | Data real-time / stream |
| `NotifierProvider` | State yang bisa diubah + logic |
| `AsyncNotifierProvider` | State async yang bisa diubah |
| `StateProvider`, `StateNotifierProvider` | Legacy di Riverpod 3.x; hindari di kode baru |

### 3.3 State Class Pattern

```dart
// notification_settings_state.dart — Selalu file terpisah dari provider

/// State untuk [NotificationSettingsNotifier].
///
/// TUJUAN: Merepresentasikan preferensi notifikasi pengguna.
class NotificationSettingsState {
  const NotificationSettingsState({
    this.enabled = false,
    this.hasPermission = false,
    this.dailyLimit = 3,
  });

  final bool enabled;
  final bool hasPermission;
  final int dailyLimit;

  NotificationSettingsState copyWith({
    bool? enabled,
    bool? hasPermission,
    int? dailyLimit,
  }) {
    return NotificationSettingsState(
      enabled: enabled ?? this.enabled,
      hasPermission: hasPermission ?? this.hasPermission,
      dailyLimit: dailyLimit ?? this.dailyLimit,
    );
  }
}
```

Untuk data async (memuat dari repository) pakai `AsyncNotifier`; UI menerima `AsyncValue`
(`when`/`switch` pada loading, error, data), bukan exception.

### 3.4 Checklist State Management

- [ ] Setiap provider punya docstring dengan TUJUAN dan DEPENDENSI
- [ ] State class immutable dengan `copyWith()`
- [ ] Tidak ada business logic di widget — semua di provider/notifier
- [ ] Provider `autoDispose` jika hanya dipakai di 1 screen
- [ ] Tidak ada `ref.read` di dalam `build()` — pakai `ref.watch`; `ref.read` hanya di callback
- [ ] Tidak memakai provider legacy di kode baru (Riverpod 3.x)

---

## 4. Routing (GoRouter)

### 4.1 Pattern

```dart
// core/router/app_router.dart

/// Konfigurasi routing aplikasi.
///
/// TUJUAN: Mengelola navigasi antar screen secara deklaratif.
/// DEPENDENSI: GoRouter, semua screen.
final appRouter = GoRouter(
  initialLocation: '/',
  routes: [
    GoRoute(
      path: '/',
      name: 'dashboard',
      builder: (context, state) => const DashboardScreen(),
    ),
    GoRoute(
      path: '/onboarding',
      name: 'onboarding',
      builder: (context, state) => const OnboardingScreen(),
    ),
    GoRoute(
      path: '/settings',
      name: 'settings',
      builder: (context, state) => const SettingsScreen(),
    ),
  ],
  redirect: (context, state) {
    // Contoh: arahkan ke /onboarding bila belum selesai. Kembalikan null
    // bila tidak perlu redirect. Jangan menaruh logic berat atau I/O di sini.
    return null;
  },
);
```

Parameter dari path, query, atau deep link adalah input tak tepercaya: parse dan validasi
(`int.tryParse`, whitelist nilai) sebelum dipakai, dan tangani nilai tidak valid dengan halaman error
(`errorBuilder`), bukan crash.

### 4.2 Navigasi

```dart
// ✅ BENAR — Pakai named routes
context.goNamed('dashboard');
context.pushNamed('settings');

// ❌ SALAH — Hardcode path
context.go('/dashboard');
Navigator.push(context, MaterialPageRoute(...));
```

---

## 5. Widget Patterns

### 5.1 Struktur Widget Standar

```dart
// features/settings/presentation/widgets/notification_switch.dart

/// Saklar untuk mengaktifkan atau menonaktifkan notifikasi.
///
/// TUJUAN: UI utama layar pengaturan — toggle notifikasi.
/// DIPANGGIL DARI: [SettingsScreen]
/// DEPENDENSI: [notificationSettingsProvider]
class NotificationSwitch extends ConsumerWidget {
  const NotificationSwitch({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final enabled = ref.watch(
      notificationSettingsProvider.select((state) => state.enabled),
    );

    return Switch(
      value: enabled,
      onChanged: (value) =>
          ref.read(notificationSettingsProvider.notifier).setEnabled(value),
    );
  }
}
```

### 5.2 Aturan Widget

1. **Const constructor** wajib jika semua parameter final.
2. **ConsumerWidget** (bukan ConsumerStatefulWidget) kecuali butuh
   controller/lifecycle.
3. **Extract sub-widget** jika `build()` > 80 baris.
4. **Private method** untuk build sub-section, prefix `_build`:
   ```dart
   Widget _buildHeader(BuildContext context) { ... }
   ```
5. **Jangan nesting widget > 5 level** — extract ke widget/method terpisah.

### 5.3 Checklist Widget

- [ ] Const constructor jika memungkinkan
- [ ] Docstring ada (TUJUAN, DIPANGGIL DARI, DEPENDENSI)
- [ ] `ref.watch` di `build()`, `ref.read` di callback
- [ ] Tidak ada magic number — pakai `AppSizes`, `AppColors`, `AppDurations`
- [ ] Responsive — pakai `MediaQuery` atau `LayoutBuilder` jika perlu

---

## 6. Native Integration (Platform Channel)

### 6.1 Pattern MethodChannel

```dart
// core/services/platform_channel_service.dart

/// Service untuk berkomunikasi dengan native Android/iOS.
///
/// TUJUAN: Abstraksi MethodChannel agar UI layer tidak tahu detail native.
/// DEPENDENSI: MethodChannel
class PlatformChannelService {
  PlatformChannelService({MethodChannel? channel})
      : _channel = channel ?? const MethodChannel('com.example.app/service');

  final MethodChannel _channel;

  /// Membaca level baterai (0–100) dari native; `null` bila tidak tersedia.
  Future<int?> batteryLevel() async {
    try {
      final result = await _channel.invokeMethod<Object?>('batteryLevel');
      // 🔒 SECURITY: data dari native adalah input tak tepercaya — validasi tipe dan rentang.
      if (result is int && result >= 0 && result <= 100) return result;
      return null;
    } on PlatformException catch (e) {
      // Log error, jangan throw ke UI langsung
      debugPrint('batteryLevel gagal: ${e.code}');
      return null;
    } on MissingPluginException {
      return null; // platform tanpa implementasi native (mis. test, web)
    }
  }

  /// Membuka halaman pengaturan sistem untuk izin tertentu.
  Future<void> openSettings() async {
    try {
      await _channel.invokeMethod<void>('openSettings');
    } on PlatformException catch (e) {
      debugPrint('openSettings gagal: ${e.code}');
    }
  }
}
```

### 6.2 Aturan Native Code

- **Kotlin** untuk Android (bukan Java).
- **Swift** untuk iOS (bukan Objective-C).
- Semua method channel terbungkus dalam `PlatformChannelService`.
- Widget dan provider **TIDAK BOLEH** langsung panggil `MethodChannel`.
- Unit test service menggunakan mock channel.
- Nama method dan argumen channel adalah kontrak: ubah sisi Dart dan native dalam commit yang sama.
- Jangan mencatat argumen atau hasil channel yang berisi data pribadi atau token.
- Fitur yang butuh izin sensitif (Accessibility, lokasi latar belakang, notifikasi): jelaskan alasannya
  ke pengguna sebelum meminta izin dan tangani kondisi izin ditolak.

---

## 7. Theme & Styling

### 7.1 Design Tokens

```dart
// core/constants/app_colors.dart
abstract final class AppColors {
  static const accent = Color(0xFF00E676);
  static const inactive = Color(0xFF424242);
  static const background = Color(0xFF121212);
  static const surface = Color(0xFF1E1E1E);
  static const onSurface = Color(0xFFE0E0E0);
  static const error = Color(0xFFCF6679);
}
```

```dart
// core/constants/app_sizes.dart
abstract final class AppSizes {
  static const double xs = 4.0;
  static const double sm = 8.0;
  static const double md = 16.0;
  static const double lg = 24.0;
  static const double xl = 32.0;
  static const double xxl = 48.0;

  // Specific sizes
  static const double buttonHeight = 48.0;
  static const double borderRadius = 12.0;
  static const double iconSize = 24.0;
}
```

```dart
// core/constants/app_durations.dart
abstract final class AppDurations {
  static const fast = Duration(milliseconds: 150);
  static const medium = Duration(milliseconds: 300);
  static const slow = Duration(milliseconds: 500);
}
```

### 7.2 Aturan Styling

- **DILARANG** inline color/size literal: `Color(0xFF...)` atau angka `16.0`
  langsung di widget.
- Semua warna, ukuran, durasi → pakai constants class atau `ThemeData`.
- Theme global via `ThemeData` di `app_theme.dart`.
- Mode terang/gelap mengikuti kebutuhan produk (PRD atau keputusan tim); bila tidak ada keputusan,
  dukung keduanya lewat `ThemeMode.system`, jangan menetapkan sendiri.
- Warna dan ukuran yang sudah ada di `ThemeData` dipakai lewat `Theme.of(context)`, bukan diduplikasi.

---
