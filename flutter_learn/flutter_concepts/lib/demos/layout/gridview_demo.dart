import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// GridView — a scrolling 2D grid. Uses SliverGridDelegateWithFixedCrossAxisCount
/// to set the column count and tile shape.
class GridViewDemo extends StatelessWidget {
  const GridViewDemo({super.key});

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return DemoPage(
      title: 'GridView',
      scrollable: false,
      explanation:
          'GridView.builder lays children out in a scrollable grid. The '
          'gridDelegate decides the structure — here, a fixed 3 columns with '
          'square tiles and gaps. Swap to maxCrossAxisExtent to make columns '
          'adapt to width instead.',
      child: Expanded(
        child: GridView.builder(
          itemCount: 30,
          gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
            crossAxisCount: 3, // 3 columns
            crossAxisSpacing: 8,
            mainAxisSpacing: 8,
            childAspectRatio: 1, // square tiles
          ),
          itemBuilder: (context, index) {
            return Container(
              decoration: BoxDecoration(
                color: Color.lerp(
                  scheme.primaryContainer,
                  scheme.tertiaryContainer,
                  index / 30,
                ),
                borderRadius: BorderRadius.circular(12),
              ),
              alignment: Alignment.center,
              child: Text('${index + 1}',
                  style: Theme.of(context).textTheme.titleLarge),
            );
          },
        ),
      ),
    );
  }
}
