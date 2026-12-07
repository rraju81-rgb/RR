import 'package:flutter/material.dart';

import '../../widgets/fan_gate.dart';

/// Demo screen for [FanGate]: a button opens and closes the gate.
class FanGateScreen extends StatefulWidget {
  const FanGateScreen({super.key});

  @override
  State<FanGateScreen> createState() => _FanGateScreenState();
}

class _FanGateScreenState extends State<FanGateScreen> {
  bool _open = false;
  int _wings = 6;
  FanGateStatus _status = FanGateStatus.closed;

  String get _statusLabel {
    switch (_status) {
      case FanGateStatus.closed:
        return 'Closed';
      case FanGateStatus.opening:
        return 'Opening…';
      case FanGateStatus.open:
        return 'Open';
      case FanGateStatus.closing:
        return 'Closing…';
    }
  }

  Color get _statusColor {
    switch (_status) {
      case FanGateStatus.closed:
        return const Color(0xFFEF4444);
      case FanGateStatus.open:
        return const Color(0xFF22C55E);
      case FanGateStatus.opening:
      case FanGateStatus.closing:
        return const Color(0xFFF59E0B);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFF0A0E21),
      appBar: AppBar(
        title: const Text('Fan Gate'),
        backgroundColor: Colors.transparent,
        elevation: 0,
      ),
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(20),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Container(
                decoration: BoxDecoration(
                  borderRadius: BorderRadius.circular(16),
                  gradient: const LinearGradient(
                    begin: Alignment.topCenter,
                    end: Alignment.bottomCenter,
                    colors: [Color(0xFF0B1530), Color(0xFF1A1F3C)],
                  ),
                ),
                clipBehavior: Clip.antiAlias,
                child: FanGate(
                  open: _open,
                  wingCount: _wings,
                  onStatusChanged: (s) => setState(() => _status = s),
                ),
              ),
              const SizedBox(height: 20),
              Row(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Icon(Icons.circle, size: 12, color: _statusColor),
                  const SizedBox(width: 8),
                  Text(
                    _statusLabel,
                    style: const TextStyle(
                      color: Colors.white,
                      fontSize: 18,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 20),
              FilledButton.icon(
                style: FilledButton.styleFrom(
                  backgroundColor: const Color(0xFFF97316),
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(12),
                  ),
                ),
                onPressed: () => setState(() => _open = !_open),
                icon: Icon(_open ? Icons.lock_outline : Icons.lock_open),
                label: Text(
                  _open ? 'Close gate' : 'Open gate',
                  style: const TextStyle(fontSize: 16),
                ),
              ),
              const SizedBox(height: 16),
              Row(
                children: [
                  const Text('Wings',
                      style: TextStyle(color: Color(0xFF94A3B8))),
                  Expanded(
                    child: Slider(
                      value: _wings.toDouble(),
                      min: 3,
                      max: 9,
                      divisions: 6,
                      label: '$_wings',
                      activeColor: const Color(0xFFF97316),
                      onChanged: (v) => setState(() => _wings = v.round()),
                    ),
                  ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }
}
