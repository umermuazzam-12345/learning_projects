import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// A visual catalog of the everyday Material widgets you'll reach for
/// constantly: text, icons, buttons, inputs, indicators, avatars, chips,
/// badges, tooltips, dividers.
class CommonWidgetsDemo extends StatelessWidget {
  const CommonWidgetsDemo({super.key});

  @override
  Widget build(BuildContext context) {
    return DemoPage(
      title: 'Common widgets',
      explanation:
          'These are the building blocks you use in almost every screen. '
          'Material 3 ships several button "flavors" (filled, tonal, '
          'outlined, text) plus icons, chips, avatars, badges and more.',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _section(context, 'Buttons'),
          Wrap(
            spacing: 8,
            runSpacing: 4,
            crossAxisAlignment: WrapCrossAlignment.center,
            children: [
              ElevatedButton(onPressed: () {}, child: const Text('Elevated')),
              FilledButton(onPressed: () {}, child: const Text('Filled')),
              FilledButton.tonal(onPressed: () {}, child: const Text('Tonal')),
              OutlinedButton(onPressed: () {}, child: const Text('Outlined')),
              TextButton(onPressed: () {}, child: const Text('Text')),
              IconButton(onPressed: () {}, icon: const Icon(Icons.favorite)),
              const FloatingActionButton.small(
                onPressed: null,
                child: Icon(Icons.add),
              ),
            ],
          ),
          _section(context, 'Icons & avatars'),
          Row(
            children: const [
              Icon(Icons.home, size: 32),
              SizedBox(width: 12),
              Icon(Icons.star, color: Colors.amber, size: 32),
              SizedBox(width: 12),
              CircleAvatar(child: Text('AB')),
              SizedBox(width: 12),
              CircleAvatar(
                backgroundColor: Colors.teal,
                child: Icon(Icons.bolt, color: Colors.white),
              ),
            ],
          ),
          _section(context, 'Chips & badges'),
          Wrap(
            spacing: 8,
            children: [
              const Chip(label: Text('Basic chip')),
              Chip(
                avatar: const Icon(Icons.tag, size: 18),
                label: const Text('With avatar'),
                onDeleted: () {},
              ),
              const Badge(
                label: Text('9+'),
                child: Icon(Icons.notifications, size: 32),
              ),
            ],
          ),
          _section(context, 'Indicators'),
          Row(
            children: const [
              CircularProgressIndicator(),
              SizedBox(width: 16),
              Expanded(child: LinearProgressIndicator(value: 0.6)),
            ],
          ),
          _section(context, 'Tooltip & divider'),
          Tooltip(
            message: 'Long-press or hover me',
            child: Row(
              children: const [
                Icon(Icons.info_outline),
                SizedBox(width: 8),
                Text('Hover for a tooltip'),
              ],
            ),
          ),
          const Divider(height: 32),
          const Text('Divider above ⬆ separates content.'),
        ],
      ),
    );
  }

  Widget _section(BuildContext context, String title) => Padding(
        padding: const EdgeInsets.only(top: 20, bottom: 8),
        child: Text(title, style: Theme.of(context).textTheme.titleMedium),
      );
}
