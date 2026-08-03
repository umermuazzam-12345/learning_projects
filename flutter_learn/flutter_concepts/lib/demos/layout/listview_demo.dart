import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// ListView — the workhorse scrolling list. Demonstrates ListView.builder
/// (lazy, the one you should almost always use), .separated, dismissible rows,
/// and pull-to-refresh.
class ListViewDemo extends StatefulWidget {
  const ListViewDemo({super.key});

  @override
  State<ListViewDemo> createState() => _ListViewDemoState();
}

class _ListViewDemoState extends State<ListViewDemo> {
  List<int> _items = List.generate(30, (i) => i + 1);

  Future<void> _refresh() async {
    await Future<void>.delayed(const Duration(seconds: 1));
    setState(() => _items = List.generate(30, (i) => i + 1));
  }

  @override
  Widget build(BuildContext context) {
    // scrollable:false because ListView does its own scrolling — nesting it in
    // a SingleChildScrollView would conflict.
    return DemoPage(
      title: 'ListView',
      scrollable: false,
      explanation:
          'ListView.builder lazily builds only the rows on screen — essential '
          'for long/infinite lists (React would need react-window for this). '
          'Swipe a row to dismiss it; pull down to refresh.',
      child: Expanded(
        child: RefreshIndicator(
          onRefresh: _refresh,
          child: ListView.separated(
            itemCount: _items.length,
            separatorBuilder: (_, _) => const Divider(height: 1),
            itemBuilder: (context, index) {
              final value = _items[index];
              return Dismissible(
                key: ValueKey(value), // stable identity so Flutter tracks rows
                background: Container(
                  color: Theme.of(context).colorScheme.errorContainer,
                  alignment: Alignment.centerLeft,
                  padding: const EdgeInsets.only(left: 16),
                  child: const Icon(Icons.delete),
                ),
                onDismissed: (_) {
                  setState(() => _items.removeAt(index));
                  ScaffoldMessenger.of(context).showSnackBar(
                    SnackBar(content: Text('Removed item $value')),
                  );
                },
                child: ListTile(
                  leading: CircleAvatar(child: Text('$value')),
                  title: Text('Item $value'),
                  subtitle: const Text('Swipe left/right to dismiss'),
                  trailing: const Icon(Icons.drag_handle),
                ),
              );
            },
          ),
        ),
      ),
    );
  }
}
