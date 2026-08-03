import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// Stack & Positioned — overlap widgets on top of each other, like CSS
/// `position: absolute`. Great for badges, overlays, and layered UI.
class StackDemo extends StatelessWidget {
  const StackDemo({super.key});

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return DemoPage(
      title: 'Stack & Positioned',
      explanation:
          'Stack paints children on top of each other in order. Positioned '
          'pins a child to edges (top/left/right/bottom), like absolute '
          'positioning. Align places a child by fractional alignment. Used for '
          'overlays, badges, captions over images.',
      child: Column(
        children: [
          SizedBox(
            height: 220,
            width: double.infinity,
            child: Stack(
              children: [
                // First child = bottom layer (fills via Positioned.fill).
                Positioned.fill(
                  child: DecoratedBox(
                    decoration: BoxDecoration(
                      gradient: LinearGradient(
                        begin: Alignment.topLeft,
                        end: Alignment.bottomRight,
                        colors: [scheme.primaryContainer, scheme.tertiaryContainer],
                      ),
                      borderRadius: BorderRadius.circular(12),
                    ),
                  ),
                ),
                // Pinned to top-left.
                const Positioned(
                  top: 12,
                  left: 12,
                  child: Chip(label: Text('top-left')),
                ),
                // Pinned to bottom-right.
                const Positioned(
                  bottom: 12,
                  right: 12,
                  child: Chip(label: Text('bottom-right')),
                ),
                // Centered with Align.
                const Align(
                  alignment: Alignment.center,
                  child: Icon(Icons.layers, size: 64),
                ),
              ],
            ),
          ),
          const SizedBox(height: 24),
          // Classic use case: a notification badge layered over an icon.
          Stack(
            clipBehavior: Clip.none, // let the badge spill outside the box
            children: [
              const Icon(Icons.shopping_cart, size: 48),
              Positioned(
                right: -4,
                top: -4,
                child: CircleAvatar(
                  radius: 11,
                  backgroundColor: scheme.error,
                  child: Text('3',
                      style: TextStyle(color: scheme.onError, fontSize: 12)),
                ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          const Text('A badge positioned over an icon.'),
        ],
      ),
    );
  }
}
