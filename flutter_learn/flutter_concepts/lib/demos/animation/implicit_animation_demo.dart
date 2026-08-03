import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// Implicit animations — the easy 90%. Widgets named Animated* tween between
/// old and new values automatically whenever you rebuild with new properties.
/// No controllers, no tickers: just change a value in setState and it animates.
class ImplicitAnimationDemo extends StatefulWidget {
  const ImplicitAnimationDemo({super.key});

  @override
  State<ImplicitAnimationDemo> createState() => _ImplicitAnimationDemoState();
}

class _ImplicitAnimationDemoState extends State<ImplicitAnimationDemo> {
  bool _big = false;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return DemoPage(
      title: 'Implicit animations',
      explanation:
          'AnimatedContainer, AnimatedOpacity, AnimatedAlign, etc. interpolate '
          'between their old and new property values over `duration` whenever '
          'the widget rebuilds. You just toggle state — Flutter animates the '
          'difference. This covers most everyday motion. Tap the box.',
      child: Column(
        children: [
          GestureDetector(
            onTap: () => setState(() => _big = !_big),
            child: AnimatedContainer(
              duration: const Duration(milliseconds: 400),
              curve: Curves.easeInOut, // easing function
              width: _big ? 220 : 120,
              height: _big ? 220 : 120,
              decoration: BoxDecoration(
                color: _big ? scheme.tertiary : scheme.primary,
                borderRadius: BorderRadius.circular(_big ? 110 : 16),
              ),
              child: const Center(
                child: Icon(Icons.touch_app, color: Colors.white, size: 40),
              ),
            ),
          ),
          const SizedBox(height: 24),
          // AnimatedOpacity fades; AnimatedRotation spins — same idea.
          AnimatedOpacity(
            opacity: _big ? 1 : 0.2,
            duration: const Duration(milliseconds: 400),
            child: AnimatedRotation(
              turns: _big ? 0.5 : 0,
              duration: const Duration(milliseconds: 400),
              child: const Icon(Icons.sync, size: 48),
            ),
          ),
          const SizedBox(height: 24),
          // TweenAnimationBuilder animates any value on first build / on change.
          TweenAnimationBuilder<double>(
            tween: Tween(begin: 0, end: _big ? 1 : 0),
            duration: const Duration(milliseconds: 600),
            builder: (context, t, child) => Transform.rotate(
              angle: t * 2 * math.pi,
              child: child,
            ),
            child: const Icon(Icons.star, size: 48, color: Colors.amber),
          ),
          const SizedBox(height: 16),
          const Text('Tap the box to toggle all three animations.'),
        ],
      ),
    );
  }
}
