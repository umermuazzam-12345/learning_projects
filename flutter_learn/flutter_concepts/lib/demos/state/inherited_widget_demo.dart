import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// InheritedWidget — the low-level primitive that powers Theme.of(context),
/// MediaQuery.of(context), and the `provider` package. It pushes data DOWN the
/// tree so any descendant can read it with `.of(context)` without prop-drilling.
/// This is Flutter's equivalent of React Context.
class InheritedWidgetDemo extends StatefulWidget {
  const InheritedWidgetDemo({super.key});

  @override
  State<InheritedWidgetDemo> createState() => _InheritedWidgetDemoState();
}

class _InheritedWidgetDemoState extends State<InheritedWidgetDemo> {
  int _count = 0;

  @override
  Widget build(BuildContext context) {
    return DemoPage(
      title: 'InheritedWidget',
      explanation:
          'InheritedWidget is React Context. It sits above a subtree and any '
          'descendant reads it via CounterScope.of(context) — no passing props '
          'through every level. When its data changes, only the widgets that '
          'READ it rebuild. Theme/MediaQuery/Provider are all built on this.',
      child: CounterScope(
        count: _count,
        increment: () => setState(() => _count++),
        // These nested widgets get NO props — they reach into the scope.
        child: const Padding(
          padding: EdgeInsets.all(8),
          child: Column(
            children: [
              _DeeplyNestedDisplay(),
              SizedBox(height: 16),
              _DeeplyNestedButton(),
            ],
          ),
        ),
      ),
    );
  }
}

/// The InheritedWidget itself. Exposes [of] to read it and decides via
/// [updateShouldNotify] whether dependents must rebuild.
class CounterScope extends InheritedWidget {
  const CounterScope({
    super.key,
    required this.count,
    required this.increment,
    required super.child,
  });

  final int count;
  final VoidCallback increment;

  static CounterScope of(BuildContext context) {
    // dependOnInheritedWidgetOfExactType registers the caller as a dependent,
    // so it rebuilds when this widget's data changes.
    final scope = context.dependOnInheritedWidgetOfExactType<CounterScope>();
    assert(scope != null, 'No CounterScope found in context');
    return scope!;
  }

  @override
  bool updateShouldNotify(CounterScope oldWidget) => count != oldWidget.count;
}

class _DeeplyNestedDisplay extends StatelessWidget {
  const _DeeplyNestedDisplay();

  @override
  Widget build(BuildContext context) {
    // Reads count straight from context — no constructor params.
    final count = CounterScope.of(context).count;
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Text('$count', style: Theme.of(context).textTheme.displayMedium),
      ),
    );
  }
}

class _DeeplyNestedButton extends StatelessWidget {
  const _DeeplyNestedButton();

  @override
  Widget build(BuildContext context) {
    return FilledButton.icon(
      onPressed: CounterScope.of(context).increment,
      icon: const Icon(Icons.add),
      label: const Text('Increment (read from context)'),
    );
  }
}
