/// Provider level baterai.
///
/// TUJUAN: Menyimpan level baterai terakhir.
import 'package:flutter_riverpod/legacy.dart';

final batteryProvider = StateProvider<int>((ref) => 0);
