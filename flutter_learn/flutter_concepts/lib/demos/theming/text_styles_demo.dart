import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// Typography — the Material text theme scale and TextStyle properties.
class TextStylesDemo extends StatelessWidget {
  const TextStylesDemo({super.key});

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;

    // The Material type scale: pick a named style instead of guessing sizes.
    final scale = <(String, TextStyle?)>[
      ('displayLarge', t.displayLarge),
      ('headlineMedium', t.headlineMedium),
      ('titleLarge', t.titleLarge),
      ('bodyLarge', t.bodyLarge),
      ('bodyMedium', t.bodyMedium),
      ('labelSmall', t.labelSmall),
    ];

    return DemoPage(
      title: 'Text & typography',
      explanation:
          'Theme.of(context).textTheme is the Material type scale — use named '
          'roles (titleLarge, bodyMedium…) for consistency instead of hard '
          'sizes. TextStyle controls weight, color, spacing, decoration. '
          'Text.rich/TextSpan styles parts of a string differently.',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          for (final (name, style) in scale)
            Padding(
              padding: const EdgeInsets.symmetric(vertical: 4),
              child: Text(name, style: style),
            ),
          const Divider(height: 32),
          Text('TextStyle properties',
              style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          const Text('bold',
              style: TextStyle(fontWeight: FontWeight.bold, fontSize: 18)),
          const Text('italic',
              style: TextStyle(fontStyle: FontStyle.italic, fontSize: 18)),
          const Text('underline',
              style: TextStyle(decoration: TextDecoration.underline, fontSize: 18)),
          const Text('l e t t e r   s p a c i n g',
              style: TextStyle(letterSpacing: 3, fontSize: 18)),
          const Divider(height: 32),
          Text('Rich text (multiple styles in one paragraph)',
              style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          Text.rich(
            TextSpan(
              style: t.bodyLarge,
              children: [
                const TextSpan(text: 'Flutter '),
                TextSpan(
                  text: 'renders',
                  style: TextStyle(
                    fontWeight: FontWeight.bold,
                    color: Theme.of(context).colorScheme.primary,
                  ),
                ),
                const TextSpan(text: ' every pixel itself — '),
                const TextSpan(
                  text: 'no platform widgets.',
                  style: TextStyle(fontStyle: FontStyle.italic),
                ),
              ],
            ),
          ),
          const SizedBox(height: 16),
          // overflow + maxLines: how to handle text that doesn't fit.
          Text(
            'This very long line is clamped to a single line and ends with an '
            'ellipsis when it overflows its available width. ' * 2,
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
          ),
        ],
      ),
    );
  }
}
