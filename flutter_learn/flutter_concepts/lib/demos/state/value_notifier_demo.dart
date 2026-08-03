import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// ValueNotifier + ValueListenableBuilder — the lightest built-in reactive
/// state, no packages needed. A `ValueNotifier<T>` holds one value and notifies
/// listeners when it changes; ValueListenableBuilder rebuilds ONLY its builder,
/// not the whole widget. Great for surgical, targeted rebuilds.
class ValueNotifierDemo extends StatefulWidget {
  const ValueNotifierDemo({super.key});

  @override
  State<ValueNotifierDemo> createState() => _ValueNotifierDemoState();
}

class _ValueNotifierDemoState extends State<ValueNotifierDemo> {
  // Holds an int; survives rebuilds because it lives in the State object.
  final _counter = ValueNotifier<int>(0);

  @override
  void dispose() {
    _counter.dispose(); // always dispose notifiers to free listeners
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return DemoPage(
      title: 'ValueNotifier',
      explanation:
          'ValueNotifier<T> is a tiny observable holding one value. '
          'ValueListenableBuilder subscribes and rebuilds ONLY the wrapped '
          'subtree when the value changes — not the parent. Note this whole '
          'page does NOT call setState; only the number below rebuilds. '
          'Remember to dispose() the notifier.',
      child: Column(
        children: [
          // Only this builder re-runs when _counter.value changes.
          ValueListenableBuilder<int>(
            valueListenable: _counter,
            builder: (context, value, child) {
              return Card(
                child: Padding(
                  padding: const EdgeInsets.all(24),
                  child: Text('$value',
                      style: Theme.of(context).textTheme.displayMedium),
                ),
              );
            },
          ),
          const SizedBox(height: 16),
          FilledButton.icon(
            // Updating .value triggers listeners — no setState involved.
            onPressed: () => _counter.value++,
            icon: const Icon(Icons.add),
            label: const Text('Increment via .value'),
          ),
        ],
      ),
    );
  }
}
