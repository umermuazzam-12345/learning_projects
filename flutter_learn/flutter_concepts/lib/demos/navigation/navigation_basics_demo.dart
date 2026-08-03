import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// Navigator basics — push a route, pop back, pass data forward, and return a
/// result back. The Navigator is a stack: push adds a screen on top, pop
/// removes it. Like a browser history stack you control directly.
class NavigationBasicsDemo extends StatefulWidget {
  const NavigationBasicsDemo({super.key});

  @override
  State<NavigationBasicsDemo> createState() => _NavigationBasicsDemoState();
}

class _NavigationBasicsDemoState extends State<NavigationBasicsDemo> {
  String _result = '(nothing returned yet)';

  Future<void> _openDetail() async {
    // push returns a Future that completes when the pushed route pops.
    // The popped value flows back here — like awaiting a dialog's result.
    final returned = await Navigator.push<String>(
      context,
      MaterialPageRoute(
        builder: (_) => const _DetailScreen(message: 'Sent from the list'),
      ),
    );
    if (!mounted) return; // guard: the widget may be gone after the await
    setState(() => _result = returned ?? '(popped with no value)');
  }

  @override
  Widget build(BuildContext context) {
    return DemoPage(
      title: 'Navigation basics',
      explanation:
          'Navigator is a stack of routes. Navigator.push adds a screen; '
          'Navigator.pop removes it and can return a value. push() returns a '
          'Future that resolves with whatever the next screen pops — perfect '
          'for "pick something and come back". Data flows forward via the '
          'constructor, backward via pop(value).',
      child: Column(
        children: [
          FilledButton.icon(
            onPressed: _openDetail,
            icon: const Icon(Icons.open_in_new),
            label: const Text('Open detail screen'),
          ),
          const SizedBox(height: 16),
          Card(
            child: ListTile(
              leading: const Icon(Icons.call_received),
              title: const Text('Result returned from detail:'),
              subtitle: Text(_result),
            ),
          ),
        ],
      ),
    );
  }
}

/// The pushed screen. Receives [message] via its constructor (data forward),
/// and returns a String via Navigator.pop (data backward).
class _DetailScreen extends StatelessWidget {
  const _DetailScreen({required this.message});
  final String message;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Detail screen')),
      body: Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Text('Received: "$message"',
                  style: Theme.of(context).textTheme.titleLarge),
              const SizedBox(height: 24),
              FilledButton(
                onPressed: () => Navigator.pop(context, 'Accepted ✓'),
                child: const Text('Pop with "Accepted"'),
              ),
              const SizedBox(height: 8),
              OutlinedButton(
                onPressed: () => Navigator.pop(context, 'Declined ✗'),
                child: const Text('Pop with "Declined"'),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
