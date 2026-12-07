import 'dart:math' as math;

import 'package:flutter/material.dart';

/// Status of a [FanGate].
enum FanGateStatus { closed, opening, open, closing }

/// A fan-folding gate.
///
/// Each wing is a horizontal bar hinged on the pillar at its own height.
/// To open, the wings swing up through 90°, one after another, starting at
/// the top, and fold into the pillar like the blades of a fan. Closing runs
/// the same motion in reverse, bottom wing first.
///
/// The top wing always leads, so a wing never sweeps through the one above it.
///
/// The widget keeps a 1.3 aspect ratio: open wings stand above the pillars.
class FanGate extends StatefulWidget {
  const FanGate({
    super.key,
    this.open = false,
    this.wingCount = 6,
    this.duration = const Duration(milliseconds: 3200),
    this.wingColor = const Color(0xFFE2E8F0),
    this.pillarColor = const Color(0xFF334155),
    this.accentColor = const Color(0xFFF97316),
    this.onStatusChanged,
  });

  /// Whether the gate should be open. Change it to animate.
  final bool open;

  /// Number of wings per leaf.
  final int wingCount;

  /// Time for a full open or close.
  final Duration duration;

  final Color wingColor;
  final Color pillarColor;

  /// Colour of the stripe on each wing.
  final Color accentColor;

  final ValueChanged<FanGateStatus>? onStatusChanged;

  @override
  State<FanGate> createState() => _FanGateState();
}

class _FanGateState extends State<FanGate> with TickerProviderStateMixin {
  late final AnimationController _controller;
  late final AnimationController _blink;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: widget.duration,
      value: widget.open ? 1 : 0,
    )..addStatusListener(_onStatus);
    _blink = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 500),
    );
  }

  @override
  void didUpdateWidget(FanGate oldWidget) {
    super.didUpdateWidget(oldWidget);
    _controller.duration = widget.duration;
    if (widget.open != oldWidget.open) {
      if (widget.open) {
        _controller.forward();
      } else {
        _controller.reverse();
      }
      _blink.repeat(reverse: true);
    }
  }

  void _onStatus(AnimationStatus status) {
    final FanGateStatus gateStatus;
    switch (status) {
      case AnimationStatus.forward:
        gateStatus = FanGateStatus.opening;
        break;
      case AnimationStatus.reverse:
        gateStatus = FanGateStatus.closing;
        break;
      case AnimationStatus.completed:
        gateStatus = FanGateStatus.open;
        _blink.stop();
        break;
      case AnimationStatus.dismissed:
        gateStatus = FanGateStatus.closed;
        _blink.stop();
        break;
    }
    // forward()/reverse() fire this synchronously from didUpdateWidget, i.e.
    // during the parent's build, so report after the frame.
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted) widget.onStatusChanged?.call(gateStatus);
    });
  }

  @override
  void dispose() {
    _controller.dispose();
    _blink.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return AspectRatio(
      aspectRatio: 1.3,
      child: AnimatedBuilder(
        animation: Listenable.merge([_controller, _blink]),
        builder: (context, _) => CustomPaint(
          painter: FanGatePainter(
            progress: _controller.value,
            moving: _controller.isAnimating,
            blink: _blink.value,
            wingCount: widget.wingCount,
            wingColor: widget.wingColor,
            pillarColor: widget.pillarColor,
            accentColor: widget.accentColor,
          ),
        ),
      ),
    );
  }
}

/// Paints a [FanGate] at a given [progress] (0 = closed, 1 = open).
class FanGatePainter extends CustomPainter {
  FanGatePainter({
    required this.progress,
    required this.moving,
    required this.blink,
    required this.wingCount,
    required this.wingColor,
    required this.pillarColor,
    required this.accentColor,
  });

  final double progress;
  final bool moving;
  final double blink;
  final int wingCount;
  final Color wingColor;
  final Color pillarColor;
  final Color accentColor;

  /// Fraction of the run that each wing spends moving. The rest is the
  /// stagger between wings, which is what makes them fan out.
  static const double _wingShare = 0.55;

  /// Angle of wing [i] (0 = bottom wing) in radians, 0 = closed, π/2 = open.
  double wingAngle(int i) {
    final n = wingCount;
    // Top wing starts first.
    final order = n - 1 - i;
    final stagger = n > 1 ? (1 - _wingShare) / (n - 1) : 0.0;
    final start = order * stagger;
    final t = ((progress - start) / _wingShare).clamp(0.0, 1.0);
    return Curves.easeInOutCubic.transform(t) * math.pi / 2;
  }

  @override
  void paint(Canvas canvas, Size size) {
    final w = size.width;
    final h = size.height;
    final groundY = h * 0.95;
    final pillarW = w * 0.07;
    final pillarH = h * 0.44;
    final pillarTop = groundY - pillarH;

    _paintGround(canvas, size, groundY);

    final leftPillar = Rect.fromLTWH(w * 0.05, pillarTop, pillarW, pillarH);
    final rightPillar =
        Rect.fromLTWH(w * 0.95 - pillarW, pillarTop, pillarW, pillarH);
    // Wings hinge on the pillar centre line and meet in the middle.
    final reach =
        (rightPillar.center.dx - leftPillar.center.dx) / 2 - w * 0.004;

    // Wings are painted before the pillars so they slide behind the pillar
    // face as they fold.
    _paintLeaf(canvas, Offset(leftPillar.center.dx, groundY), pillarH, reach,
        mirror: false);
    _paintLeaf(canvas, Offset(rightPillar.center.dx, groundY), pillarH, reach,
        mirror: true);

    _paintPillar(canvas, leftPillar);
    _paintPillar(canvas, rightPillar);
  }

  void _paintGround(Canvas canvas, Size size, double groundY) {
    final road = Paint()..color = const Color(0xFF1E293B);
    canvas.drawRect(
        Rect.fromLTRB(0, groundY, size.width, size.height), road);
    final line = Paint()
      ..color = const Color(0xFF475569)
      ..strokeWidth = 2;
    canvas.drawLine(Offset(0, groundY), Offset(size.width, groundY), line);
  }

  void _paintLeaf(Canvas canvas, Offset hingeBase, double pillarH, double reach,
      {required bool mirror}) {
    final barH = pillarH * 0.08;
    final bottomGap = pillarH * 0.14;
    final spacing =
        wingCount > 1 ? (pillarH * 0.80 - bottomGap) / (wingCount - 1) : 0.0;
    final hingeInset = barH * 0.6;

    for (var i = 0; i < wingCount; i++) {
      final angle = wingAngle(i);
      final pivot =
          Offset(hingeBase.dx, hingeBase.dy - bottomGap - i * spacing);

      canvas.save();
      canvas.translate(pivot.dx, pivot.dy);
      // Closed points toward the opening; open points straight up.
      canvas.rotate(mirror ? angle : -angle);
      if (mirror) canvas.scale(-1, 1);

      final bar = RRect.fromRectAndRadius(
        Rect.fromLTWH(-hingeInset, -barH / 2, reach + hingeInset, barH),
        Radius.circular(barH * 0.35),
      );

      // Shadow.
      canvas.drawRRect(
        bar.shift(Offset(0, barH * 0.25)),
        Paint()
          ..color = Colors.black.withOpacity(0.35)
          ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 3),
      );

      // Body with a metallic gradient.
      canvas.drawRRect(
        bar,
        Paint()
          ..shader = LinearGradient(
            begin: Alignment.topCenter,
            end: Alignment.bottomCenter,
            colors: [
              Color.lerp(wingColor, Colors.white, 0.5)!,
              wingColor,
              Color.lerp(wingColor, Colors.black, 0.35)!,
            ],
          ).createShader(bar.outerRect),
      );

      // Accent stripe along the wing.
      final stripe = Rect.fromLTWH(
          reach * 0.08, -barH * 0.12, reach * 0.86, barH * 0.24);
      canvas.drawRRect(
        RRect.fromRectAndRadius(stripe, Radius.circular(barH * 0.12)),
        Paint()..color = accentColor,
      );

      // Rubber end cap where the leaves meet.
      canvas.drawRRect(
        RRect.fromRectAndRadius(
          Rect.fromLTWH(reach - barH * 0.35, -barH / 2, barH * 0.35, barH),
          Radius.circular(barH * 0.3),
        ),
        Paint()..color = const Color(0xFF0F172A),
      );

      // Hinge pin.
      canvas.drawCircle(
          Offset.zero, barH * 0.32, Paint()..color = const Color(0xFF94A3B8));
      canvas.restore();
    }
  }

  void _paintPillar(Canvas canvas, Rect r) {
    final body = RRect.fromRectAndCorners(
      r,
      topLeft: Radius.circular(r.width * 0.25),
      topRight: Radius.circular(r.width * 0.25),
    );
    canvas.drawRRect(
      body,
      Paint()
        ..shader = LinearGradient(
          colors: [
            Color.lerp(pillarColor, Colors.white, 0.15)!,
            pillarColor,
            Color.lerp(pillarColor, Colors.black, 0.3)!,
          ],
        ).createShader(r),
    );

    // Slot the wings fold into.
    final slot = Rect.fromCenter(
        center: Offset(r.center.dx, r.center.dy + r.height * 0.04),
        width: r.width * 0.22,
        height: r.height * 0.78);
    canvas.drawRRect(
      RRect.fromRectAndRadius(slot, Radius.circular(r.width * 0.1)),
      Paint()..color = Colors.black.withOpacity(0.35),
    );

    // Status lamp: red closed, green open, amber blinking while moving.
    final Color lamp;
    if (moving) {
      lamp = Color.lerp(const Color(0xFF78350F), const Color(0xFFF59E0B), blink)!;
    } else if (progress >= 1) {
      lamp = const Color(0xFF22C55E);
    } else {
      lamp = const Color(0xFFEF4444);
    }
    final lampCenter = Offset(r.center.dx, r.top + r.width * 0.45);
    final lampR = r.width * 0.2;
    canvas.drawCircle(
      lampCenter,
      lampR * 2.2,
      Paint()
        ..color = lamp.withOpacity(0.35)
        ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 8),
    );
    canvas.drawCircle(lampCenter, lampR, Paint()..color = lamp);
  }

  @override
  bool shouldRepaint(FanGatePainter old) =>
      old.progress != progress ||
      old.moving != moving ||
      old.blink != blink ||
      old.wingCount != wingCount ||
      old.wingColor != wingColor ||
      old.pillarColor != pillarColor ||
      old.accentColor != accentColor;
}
