import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// Responsive & adaptive layout — LayoutBuilder and MediaQuery let one screen
/// reshape itself for phone vs tablet vs desktop. Resize the window (on
/// Windows/web) and watch the layout switch.
class ResponsiveDemo extends StatelessWidget {
  const ResponsiveDemo({super.key});

  @override
  Widget build(BuildContext context) {
    // MediaQuery gives you the screen size, orientation, text scale, padding
    // (notches), and platform brightness.
    final media = MediaQuery.of(context);

    return DemoPage(
      title: 'Responsive layout',
      explanation:
          'LayoutBuilder gives you the max width AVAILABLE to this widget and '
          'rebuilds when it changes — use it to switch layouts at breakpoints. '
          'MediaQuery gives you whole-screen info (size, orientation, text '
          'scale). Resize the window to cross the 600px breakpoint.',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Card(
            child: Padding(
              padding: const EdgeInsets.all(12),
              child: Text(
                'MediaQuery:\n'
                'size = ${media.size.width.toStringAsFixed(0)} × '
                '${media.size.height.toStringAsFixed(0)}\n'
                'orientation = ${media.orientation.name}\n'
                'devicePixelRatio = ${media.devicePixelRatio}',
                style: const TextStyle(fontFamily: 'monospace'),
              ),
            ),
          ),
          const SizedBox(height: 16),
          // LayoutBuilder: choose a layout based on available width.
          LayoutBuilder(
            builder: (context, constraints) {
              final isWide = constraints.maxWidth >= 600;
              final badge = Container(
                padding: const EdgeInsets.all(8),
                color: isWide ? Colors.green : Colors.orange,
                child: Text(
                  isWide ? 'WIDE (≥600): side-by-side' : 'NARROW (<600): stacked',
                  style: const TextStyle(color: Colors.white),
                ),
              );
              final boxes = [
                _panel(context, 'Panel A', Colors.blue),
                _panel(context, 'Panel B', Colors.purple),
              ];
              return Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  badge,
                  const SizedBox(height: 8),
                  if (isWide)
                    Row(
                      children: [
                        Expanded(child: boxes[0]),
                        const SizedBox(width: 8),
                        Expanded(child: boxes[1]),
                      ],
                    )
                  else
                    Column(children: boxes),
                ],
              );
            },
          ),
        ],
      ),
    );
  }

  Widget _panel(BuildContext context, String label, Color color) => Container(
        height: 100,
        margin: const EdgeInsets.symmetric(vertical: 4),
        decoration: BoxDecoration(
          color: color.withValues(alpha: 0.85),
          borderRadius: BorderRadius.circular(8),
        ),
        alignment: Alignment.center,
        child: Text(label, style: const TextStyle(color: Colors.white)),
      );
}
