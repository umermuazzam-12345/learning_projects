import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// Widget lifecycle — the State callbacks and when they fire. Coming from
/// React: initState ≈ mount, didUpdateWidget ≈ props changed, dispose ≈
/// unmount, build ≈ render. This demo logs each call so you can watch the
/// order. Toggle the child to see initState/dispose; the build counter shows
/// how often build runs.
class LifecycleDemo extends StatefulWidget {
  const LifecycleDemo({super.key});

  @override
  State<LifecycleDemo> createState() => _LifecycleDemoState();
}

class _LifecycleDemoState extends State<LifecycleDemo> {
  final _log = <String>[];
  bool _showChild = true;
  int _childKey = 0;

  void _add(String entry) {
    // Schedule after the current build to avoid setState-during-build.
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted) setState(() => _log.insert(0, entry));
    });
  }

  @override
  Widget build(BuildContext context) {
    return DemoPage(
      title: 'Widget lifecycle',
      explanation:
          'StatefulWidget lifecycle: initState (once, on mount) → didChange'
          'Dependencies → build (every rebuild) → didUpdateWidget (on new '
          'config) → dispose (on unmount). React analogy: mount / render / '
          'props-update / unmount. Toggle the child and watch the log.',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Row(
            children: [
              Expanded(
                child: FilledButton.icon(
                  onPressed: () => setState(() => _showChild = !_showChild),
                  icon: Icon(_showChild ? Icons.visibility_off : Icons.visibility),
                  label: Text(_showChild ? 'Unmount child' : 'Mount child'),
                ),
              ),
              const SizedBox(width: 8),
              OutlinedButton(
                // Changing the key forces Flutter to dispose + recreate the State.
                onPressed: () => setState(() => _childKey++),
                child: const Text('Remount (new key)'),
              ),
            ],
          ),
          const SizedBox(height: 16),
          SizedBox(
            height: 90,
            child: _showChild
                ? _LifecycleChild(key: ValueKey(_childKey), onEvent: _add)
                : const Center(child: Text('(child unmounted)')),
          ),
          const Divider(height: 24),
          Text('Lifecycle log (newest first)',
              style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          Container(
            height: 220,
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: Theme.of(context).colorScheme.surfaceContainerHighest,
              borderRadius: BorderRadius.circular(8),
            ),
            child: _log.isEmpty
                ? const Text('(events appear here)')
                : ListView(
                    children: [
                      for (final line in _log)
                        Text('• $line',
                            style: const TextStyle(fontFamily: 'monospace')),
                    ],
                  ),
          ),
        ],
      ),
    );
  }
}

/// The observed child. Each lifecycle method reports itself upward.
class _LifecycleChild extends StatefulWidget {
  const _LifecycleChild({super.key, required this.onEvent});
  final void Function(String) onEvent;

  @override
  State<_LifecycleChild> createState() => _LifecycleChildState();
}

class _LifecycleChildState extends State<_LifecycleChild> {
  int _builds = 0;

  @override
  void initState() {
    super.initState();
    widget.onEvent('initState  (child mounted)');
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    widget.onEvent('didChangeDependencies');
  }

  @override
  void didUpdateWidget(covariant _LifecycleChild oldWidget) {
    super.didUpdateWidget(oldWidget);
    widget.onEvent('didUpdateWidget  (new config)');
  }

  @override
  void dispose() {
    widget.onEvent('dispose  (child unmounted)');
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    _builds++;
    widget.onEvent('build  (#$_builds)');
    return Card(
      color: Theme.of(context).colorScheme.primaryContainer,
      child: Center(child: Text('I am the child — built $_builds time(s)')),
    );
  }
}
