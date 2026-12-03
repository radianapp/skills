import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../application/battery_provider.dart';

class BatteryCard extends ConsumerWidget {
  const BatteryCard({super.key});

  static const _channel = MethodChannel('com.example.app/battery');

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final level = ref.read(batteryProvider);
    return Container(
      padding: const EdgeInsets.all(24),
      decoration: BoxDecoration(
        color: const Color(0xFF1E1E1E),
        borderRadius: BorderRadius.circular(12),
      ),
      child: Column(
        children: [
          Text('Baterai: $level%', style: const TextStyle(fontSize: 18, color: Color(0xFFE0E0E0))),
          SizedBox(height: 16),
          ElevatedButton(
            onPressed: () async {
              final v = await _channel.invokeMethod('batteryLevel');
              ref.read(batteryProvider.notifier).state = v;
            },
            child: const Text('Perbarui'),
          ),
        ],
      ),
    );
  }
}
