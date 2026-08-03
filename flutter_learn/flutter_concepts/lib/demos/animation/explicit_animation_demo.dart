import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// Explicit animations — full manual control via an AnimationController. Use
/// these when you need to play/reverse/repeat, sequence multiple animations,
/// or drive motion continuously. The controller is the clock; Tweens map its
/// 0→1 value onto real values (size, color, angle).
///
/// `SingleTickerProviderStateMixin` provides the `vsync` ticker that pauses the
/// animation when the screen isn't visible (saves battery).
class ExplicitAnimationDemo extends StatefulWidget {
  const ExplicitAnimationDemo({super.key});

  @override
  State<ExplicitAnimationDemo> createState() => _ExplicitAnimationDemoState();
}

class _ExplicitAnimationDemoState extends State<ExplicitAnimationDemo>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller;
  late final Animation<double> _scale;
  late final Animation<Color?> _color;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: const Duration(seconds: 1),
    );
    // CurvedAnimation applies easing to the controller's linear 0→1.
    final curved = CurvedAnimation(parent: _controller, curve: Curves.easeInOut);
    _scale = Tween<double>(begin: 0.5, end: 1.4).animate(curved);
    _color = ColorTween(begin: Colors.blue, end: Colors.red).animate(curved);
  }

  @override
  void dispose() {
    _controller.dispose(); // controllers MUST be disposed
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return DemoPage(
      title: 'Explicit animations',
      explanation:
          'An AnimationController is a 0→1 clock you control: forward(), '
          'reverse(), repeat(). Tweens map that value onto a size, color, or '
          'angle. AnimatedBuilder rebuilds the visual each frame. Use this when '
          'implicit animations aren\'t enough (repeat, sequence, gestures).',
      child: Column(
        children: [
          // AnimatedBuilder re-runs every frame as the controller ticks.
          AnimatedBuilder(
            animation: _controller,
            builder: (context, child) => Transform.scale(
              scale: _scale.value,
              child: Container(
                width: 120,
                height: 120,
                decoration: BoxDecoration(
                  color: _color.value,
                  borderRadius: BorderRadius.circular(16),
                ),
                child: child, // `child` is built once, not every frame
              ),
            ),
            child: const Icon(Icons.bolt, color: Colors.white, size: 48),
          ),
          const SizedBox(height: 32),
          Wrap(
            spacing: 8,
            children: [
              FilledButton(
                onPressed: () => _controller.forward(),
                child: const Text('forward'),
              ),
              FilledButton.tonal(
                onPressed: () => _controller.reverse(),
                child: const Text('reverse'),
              ),
              OutlinedButton(
                onPressed: () => _controller.repeat(reverse: true),
                child: const Text('repeat'),
              ),
              OutlinedButton(
                onPressed: () => _controller.stop(),
                child: const Text('stop'),
              ),
            ],
          ),
        ],
      ),
    );
  }
}
