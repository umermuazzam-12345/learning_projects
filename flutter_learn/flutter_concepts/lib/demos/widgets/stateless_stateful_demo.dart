import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// The single most important Flutter distinction: StatelessWidget vs
/// StatefulWidget. Side by side so the difference is obvious.
class StatelessStatefulDemo extends StatelessWidget {
  const StatelessStatefulDemo({super.key});

  @override
  Widget build(BuildContext context) {
    return DemoPage(
      title: 'Stateless vs Stateful',
      explanation:
          'StatelessWidget = a pure function of its inputs; it never changes '
          'itself (like a React function component with no useState). '
          'StatefulWidget keeps mutable state in a companion State object and '
          'calls setState() to rebuild (like a component using useState). '
          'The greeting below is stateless; the counter is stateful.',
      child: Column(
        children: const [
          _GreetingCard(name: 'Pera'), // stateless, fixed by its input
          SizedBox(height: 16),
          _CounterCard(), // stateful, changes on tap
        ],
      ),
    );
  }
}

/// Stateless: its output depends ONLY on the [name] passed in. Rebuilds only
/// when a parent gives it a different name. No internal mutable data.
class _GreetingCard extends StatelessWidget {
  const _GreetingCard({required this.name});
  final String name;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: ListTile(
        leading: const Icon(Icons.person),
        title: Text('Hello, $name'),
        subtitle: const Text('StatelessWidget — pure function of its inputs'),
      ),
    );
  }
}

/// Stateful: owns a mutable [_count]. `createState` returns the State object
/// that survives rebuilds and holds the data.
class _CounterCard extends StatefulWidget {
  const _CounterCard();

  @override
  State<_CounterCard> createState() => _CounterCardState();
}

class _CounterCardState extends State<_CounterCard> {
  int _count = 0;

  void _increment() {
    // setState tells Flutter "my data changed, rebuild this widget".
    // Mutating _count WITHOUT setState would not update the screen.
    setState(() => _count++);
  }

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          children: [
            const Text('StatefulWidget — owns mutable state'),
            const SizedBox(height: 8),
            Text('$_count',
                style: Theme.of(context).textTheme.displaySmall),
            const SizedBox(height: 8),
            Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                IconButton.filledTonal(
                  onPressed: () => setState(() => _count--),
                  icon: const Icon(Icons.remove),
                ),
                const SizedBox(width: 16),
                IconButton.filled(
                  onPressed: _increment,
                  icon: const Icon(Icons.add),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
