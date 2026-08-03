import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// Wrap — like a Row that flows onto new lines when it runs out of room
/// (CSS `flex-wrap: wrap`). Perfect for tag lists and filter chips.
class WrapDemo extends StatefulWidget {
  const WrapDemo({super.key});

  @override
  State<WrapDemo> createState() => _WrapDemoState();
}

class _WrapDemoState extends State<WrapDemo> {
  final _all = [
    'flutter', 'dart', 'widgets', 'layout', 'state', 'navigation',
    'async', 'http', 'forms', 'animation', 'gestures', 'theming',
  ];
  final _selected = <String>{'flutter', 'dart'};

  @override
  Widget build(BuildContext context) {
    return DemoPage(
      title: 'Wrap & FilterChips',
      explanation:
          'Wrap places children in a row and wraps to the next line when they '
          'overflow — no manual line breaks. spacing/runSpacing control gaps '
          'between items and between lines. Here it lays out toggleable filter '
          'chips. Tap to select.',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Wrap(
            spacing: 8,
            runSpacing: 4,
            children: [
              for (final tag in _all)
                FilterChip(
                  label: Text(tag),
                  selected: _selected.contains(tag),
                  onSelected: (on) => setState(() {
                    on ? _selected.add(tag) : _selected.remove(tag);
                  }),
                ),
            ],
          ),
          const Divider(height: 32),
          Text('Selected: ${_selected.isEmpty ? "(none)" : _selected.join(", ")}'),
        ],
      ),
    );
  }
}
