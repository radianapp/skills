/// Repository pengaturan.
///
/// TUJUAN: Membaca dan menyimpan preferensi pengguna.
abstract class SettingsRepository {
  Future<bool> loadNotificationsEnabled();
  Future<void> saveNotificationsEnabled(bool value);
}
