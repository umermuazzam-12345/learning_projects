import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// setState & "lifting state up". The parent owns the count; two children
/// (a display and a button) receive it / a callback. Same pattern as React:
/// state lives in the common ancestor, flows DOWN as data, events flow UP as
/// callbacks.
class SetStateDemo extends StatefulWidget {
  const SetStateDemo({super.key});

  @override
  State<SetStateDemo> createState() => _SetStateDemoState();
}

class _SetStateDemoState extends State<SetStateDemo> {
  int _count = 0; // single source of truth, owned by the parent

  @override
  Widget build(BuildContext context) {
    return DemoPage(
      title: 'setState & lifting state',
      explanation:
          'The parent holds _count. It passes the value DOWN to a display '
          'widget and a callback DOWN to the controls. When a button fires the '
          'callback, the parent calls setState and everything below rebuilds '
          'with the new value. Identical mental model to React useState + '
          'props + lifting state up.',
      child: Column(
        children: [
          // Child receives data only — it cannot change the count.
          _CountDisplay(count: _count),
          const SizedBox(height: 16),
          // Child receives callbacks only — it reports events upward.
          _Controls(
            onIncrement: () => setState(() => _count++),
            onDecrement: () => setState(() => _count--),
            onReset: () => setState(() => _count = 0),
          ),
        ],
      ),
    );
  }
}

class _CountDisplay extends StatelessWidget {
  const _CountDisplay({required this.count});
  final int count;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Text('$count', style: Theme.of(context).textTheme.displayMedium),
      ),
    );
  }
}

class _Controls extends StatelessWidget {
  const _Controls({
    required this.onIncrement,
    required this.onDecrement,
    required this.onReset,
  });

  final VoidCallback onIncrement;
  final VoidCallback onDecrement;
  final VoidCallback onReset;

  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisAlignment: MainAxisAlignment.center,
      children: [
        IconButton.filledTonal(onPressed: onDecrement, icon: const Icon(Icons.remove)),
        const SizedBox(width: 12),
        OutlinedButton(onPressed: onReset, child: const Text('Reset')),
        const SizedBox(width: 12),
        IconButton.filled(onPressed: onIncrement, icon: const Icon(Icons.add)),
      ],
    );
  }
}
