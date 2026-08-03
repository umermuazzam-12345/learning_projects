import 'package:flutter/material.dart';

/// Slivers & CustomScrollView — the low-level scrolling primitives. A
/// SliverAppBar that shrinks/expands as you scroll is the classic example.
///
/// This demo manages its own Scaffold (instead of DemoPage) because the
/// explanation needs to live INSIDE the scroll view as a sliver.
class SliversDemo extends StatelessWidget {
  const SliversDemo({super.key});

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Scaffold(
      // CustomScrollView composes multiple "slivers" into one scroll effect.
      body: CustomScrollView(
        slivers: [
          // A collapsing header. Scroll up and watch it shrink to a bar.
          SliverAppBar(
            expandedHeight: 200,
            pinned: true, // keep the toolbar visible when collapsed
            flexibleSpace: FlexibleSpaceBar(
              title: const Text('Slivers'),
              background: DecoratedBox(
                decoration: BoxDecoration(
                  gradient: LinearGradient(
                    begin: Alignment.topLeft,
                    end: Alignment.bottomRight,
                    colors: [scheme.primary, scheme.tertiary],
                  ),
                ),
              ),
            ),
          ),
          const SliverToBoxAdapter(
            child: Padding(
              padding: EdgeInsets.all(16),
              child: Text(
                'CustomScrollView stitches slivers together. SliverAppBar '
                'collapses as you scroll; SliverList and SliverGrid are the '
                'lazy list/grid slivers. SliverToBoxAdapter wraps a normal '
                'widget (this text) as a sliver. Scroll up to collapse the bar.',
              ),
            ),
          ),
          // A lazy list rendered as a sliver.
          SliverList.builder(
            itemCount: 20,
            itemBuilder: (context, index) => ListTile(
              leading: CircleAvatar(child: Text('${index + 1}')),
              title: Text('Sliver list row ${index + 1}'),
            ),
          ),
          // A grid sliver after the list, all in the same scroll.
          SliverGrid.count(
            crossAxisCount: 3,
            mainAxisSpacing: 4,
            crossAxisSpacing: 4,
            children: [
              for (var i = 0; i < 9; i++)
                Container(
                  color: scheme.secondaryContainer,
                  alignment: Alignment.center,
                  child: Text('grid $i'),
                ),
            ],
          ),
        ],
      ),
    );
  }
}
