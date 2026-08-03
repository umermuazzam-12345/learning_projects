import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// FutureBuilder — declaratively render a one-shot async result. It handles the
/// three states for you: waiting, error, and data. This is the idiomatic way to
/// show a spinner → result without manually juggling setState flags.
class FutureBuilderDemo extends StatefulWidget {
  const FutureBuilderDemo({super.key});

  @override
  State<FutureBuilderDemo> createState() => _FutureBuilderDemoState();
}

class _FutureBuilderDemoState extends State<FutureBuilderDemo> {
  late Future<String> _future;
  bool _shouldFail = false;

  @override
  void initState() {
    super.initState();
    _future = _load();
  }

  Future<String> _load() async {
    await Future<void>.delayed(const Duration(seconds: 1));
    if (_shouldFail) throw Exception('Could not load data');
    return 'Loaded at step ${DateTime.now().second}s';
  }

  // IMPORTANT: create the Future in initState/this handler, NOT inside build.
  // Building it in build() would restart it on every rebuild.
  void _reload() => setState(() => _future = _load());

  @override
  Widget build(BuildContext context) {
    return DemoPage(
      title: 'FutureBuilder',
      explanation:
          'FutureBuilder rebuilds as a Future moves through its states. Check '
          'snapshot.connectionState (waiting) and snapshot.hasError to render a '
          'spinner, an error, or the data — no manual loading booleans. Tip: '
          'build the Future ONCE (initState), never inside build().',
      child: Column(
        children: [
          FutureBuilder<String>(
            future: _future,
            builder: (context, snapshot) {
              // 1) Still waiting → spinner.
              if (snapshot.connectionState == ConnectionState.waiting) {
                return const Padding(
                  padding: EdgeInsets.all(24),
                  child: CircularProgressIndicator(),
                );
              }
              // 2) Failed → error UI.
              if (snapshot.hasError) {
                return _Status(
                  icon: Icons.error,
                  color: Theme.of(context).colorScheme.error,
                  text: '${snapshot.error}',
                );
              }
              // 3) Success → the data.
              return _Status(
                icon: Icons.check_circle,
                color: Colors.green,
                text: snapshot.data ?? '',
              );
            },
          ),
          const SizedBox(height: 16),
          SwitchListTile(
            title: const Text('Make the next load fail'),
            value: _shouldFail,
            onChanged: (v) => setState(() => _shouldFail = v),
          ),
          FilledButton.icon(
            onPressed: _reload,
            icon: const Icon(Icons.refresh),
            label: const Text('Reload'),
          ),
        ],
      ),
    );
  }
}

class _Status extends StatelessWidget {
  const _Status({required this.icon, required this.color, required this.text});
  final IconData icon;
  final Color color;
  final String text;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: ListTile(
        leading: Icon(icon, color: color),
        title: Text(text),
      ),
    );
  }
}
