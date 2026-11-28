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
├── power_toggle_button.dart       # Widget toggle utama
├── power_toggle_animation.dart    # Animasi terpisah
├── service_status_indicator.dart  # Indikator status
└── test_area_widget.dart          # Area uji coba
```

**Contoh salah:**
```
features/dashboard/presentation/widgets/
└── dashboard_widgets.dart         # ❌ Semua widget digabung
```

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
// ✅ BENAR — Provider di file terpisah, dengan dokumentasi
/// Provider untuk mengelola status layanan latar belakang.
///
/// TUJUAN: Mengontrol aktif/non-aktif layanan background.
/// DEPENDENSI: [PlatformChannelService], [LocalStorageService]
final sleepServiceProvider =
    NotifierProvider<SleepServiceNotifier, SleepServiceState>(
  SleepServiceNotifier.new,
);
```

```dart
// ❌ SALAH — Provider tanpa dokumentasi, logic di dalam provider
final myProvider = StateProvider<bool>((ref) {
  // Logic bisnis langsung di sini
  return someComplexLogic();
});
```

### 3.2 Hierarchy Provider

| Jenis | Kapan Dipakai |
|-------|--------------|
| `Provider` | Nilai yang tidak berubah / computed |
| `FutureProvider` | Data async sekali baca |
| `StreamProvider` | Data real-time / stream |
| `NotifierProvider` | State yang bisa diubah + logic |
| `AsyncNotifierProvider` | State async yang bisa diubah |

### 3.3 State Class Pattern

```dart
// xxx_state.dart — Selalu file terpisah dari provider

/// State untuk [SleepServiceNotifier].
///
/// TUJUAN: Merepresentasikan status layanan sleep.
class SleepServiceState {
  const SleepServiceState({
    this.isActive = false,
    this.hasPermission = false,
    this.tapCount = 0,
  });

  final bool isActive;
  final bool hasPermission;
  final int tapCount;

  SleepServiceState copyWith({
    bool? isActive,
    bool? hasPermission,
    int? tapCount,
  }) {
    return SleepServiceState(
      isActive: isActive ?? this.isActive,
      hasPermission: hasPermission ?? this.hasPermission,
      tapCount: tapCount ?? this.tapCount,
    );
  }
}
```

### 3.4 Checklist State Management

- [ ] Setiap provider punya docstring dengan TUJUAN dan DEPENDENSI
- [ ] State class immutable dengan `copyWith()`
- [ ] Tidak ada business logic di widget — semua di provider/notifier
- [ ] Provider `autoDispose` jika hanya dipakai di 1 screen
- [ ] Tidak ada `ref.read` di dalam `build()` — pakai `ref.watch`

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
    // Cek apakah onboarding sudah selesai
    // Redirect ke /onboarding jika belum
    return null;
  },
);
```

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
// features/dashboard/presentation/widgets/power_toggle_button.dart

/// Tombol toggle utama untuk mengaktifkan/menonaktifkan layanan.
///
/// TUJUAN: UI utama dashboard — toggle layanan sleep.
/// DIPANGGIL DARI: [DashboardScreen]
/// DEPENDENSI: [sleepServiceProvider]
class PowerToggleButton extends ConsumerWidget {
  const PowerToggleButton({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final isActive = ref.watch(
      sleepServiceProvider.select((state) => state.isActive),
    );

    return GestureDetector(
      onTap: () => ref.read(sleepServiceProvider.notifier).toggle(),
      child: AnimatedContainer(
        duration: AppDurations.medium,
        // ... styling
      ),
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

  /// Mengunci layar via Accessibility Service.
  Future<bool> lockScreen() async {
    try {
      final result = await _channel.invokeMethod<bool>('lockScreen');
      return result ?? false;
    } on PlatformException catch (e) {
      // Log error, jangan throw ke UI langsung
      debugPrint('lockScreen gagal: ${e.message}');
      return false;
    }
  }

  /// Mengecek apakah Accessibility Service sudah diaktifkan.
  Future<bool> isAccessibilityEnabled() async {
    try {
      final result = await _channel.invokeMethod<bool>('isAccessibilityEnabled');
      return result ?? false;
    } on PlatformException {
      return false;
    }
  }

  /// Membuka halaman pengaturan Accessibility Android.
  Future<void> openAccessibilitySettings() async {
    await _channel.invokeMethod<void>('openAccessibilitySettings');
  }
}
```

### 6.2 Aturan Native Code

- **Kotlin** untuk Android (bukan Java).
- **Swift** untuk iOS (bukan Objective-C).
- Semua method channel terbungkus dalam `PlatformChannelService`.
- Widget dan provider **TIDAK BOLEH** langsung panggil `MethodChannel`.
- Unit test service menggunakan mock channel.

---

## 7. Theme & Styling

### 7.1 Design Tokens

```dart
// core/constants/app_colors.dart
abstract final class AppColors {
  static const activeGreen = Color(0xFF00E676);
  static const inactiveGray = Color(0xFF424242);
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
  static const double toggleButtonSize = 120.0;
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
- Semua warna, ukuran, durasi → pakai constants class.
- Theme global via `ThemeData` di `app_theme.dart`.
- Dark mode sebagai default (sesuai PRD).

---
