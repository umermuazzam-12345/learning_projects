import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import 'catalog.dart';
import 'models/demo.dart';
import 'theme/theme_controller.dart';

/// The landing screen: a searchable, categorized index of every concept demo.
/// It's driven entirely by [catalog] — this widget contains no demo-specific
/// knowledge, so adding a concept never touches this file.
class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  String _query = '';

  /// Filter the catalog by the search text, dropping empty categories.
  List<DemoCategory> get _filtered {
    final q = _query.trim().toLowerCase();
    if (q.isEmpty) return catalog;
    return [
      for (final category in catalog)
        if (category.demos.any((d) => _matches(d, q)) ||
            category.name.toLowerCase().contains(q))
          DemoCategory(
            name: category.name,
            icon: category.icon,
            demos: category.name.toLowerCase().contains(q)
                ? category.demos
                : category.demos.where((d) => _matches(d, q)).toList(),
          ),
    ];
  }

  bool _matches(Demo d, String q) =>
      d.title.toLowerCase().contains(q) || d.subtitle.toLowerCase().contains(q);

  void _open(Demo demo) {
    Navigator.of(context).push(
      MaterialPageRoute(builder: demo.builder),
    );
  }

  @override
  Widget build(BuildContext context) {
    final controller = context.watch<ThemeController>();
    final categories = _filtered;

    return Scaffold(
      appBar: AppBar(
        title: const Text('Flutter Concepts'),
        actions: [
          IconButton(
            tooltip: 'Toggle light/dark',
            icon: Icon(controller.isDark ? Icons.light_mode : Icons.dark_mode),
            onPressed: controller.toggle,
          ),
        ],
      ),
      body: Column(
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 12, 16, 4),
            child: TextField(
              decoration: InputDecoration(
                hintText: 'Search $demoCount concepts…',
                prefixIcon: const Icon(Icons.search),
                border: const OutlineInputBorder(),
                isDense: true,
              ),
              onChanged: (v) => setState(() => _query = v),
            ),
          ),
          Expanded(
            child: categories.isEmpty
                ? const Center(child: Text('No concepts match your search.'))
                : ListView(
                    padding: const EdgeInsets.only(bottom: 24),
                    children: [
                      for (final category in categories)
                        _CategorySection(category: category, onTap: _open),
                    ],
                  ),
          ),
        ],
      ),
    );
  }
}

/// One expandable category with its demos as tappable tiles.
class _CategorySection extends StatelessWidget {
  const _CategorySection({required this.category, required this.onTap});

  final DemoCategory category;
  final void Function(Demo) onTap;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Theme(
      // Remove the ExpansionTile's divider lines for a cleaner look.
      data: Theme.of(context).copyWith(dividerColor: Colors.transparent),
      child: ExpansionTile(
        initiallyExpanded: true,
        leading: CircleAvatar(
          backgroundColor: scheme.primaryContainer,
          foregroundColor: scheme.onPrimaryContainer,
          child: Icon(category.icon),
        ),
        title: Text(category.name,
            style: Theme.of(context).textTheme.titleMedium),
        subtitle: Text('${category.demos.length} demo'
            '${category.demos.length == 1 ? '' : 's'}'),
        childrenPadding: const EdgeInsets.only(left: 8, right: 8, bottom: 8),
        children: [
          for (final demo in category.demos)
            Card(
              margin: const EdgeInsets.symmetric(vertical: 4),
              child: ListTile(
                title: Text(demo.title),
                subtitle: Text(demo.subtitle),
                trailing: const Icon(Icons.chevron_right),
                onTap: () => onTap(demo),
              ),
            ),
        ],
      ),
    );
  }
}
