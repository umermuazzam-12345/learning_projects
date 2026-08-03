import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// Hero animations — a shared element smoothly flies between two screens during
/// a route transition. Wrap the source and destination widgets in Hero widgets
/// with the SAME tag, and Flutter interpolates position/size automatically.
class HeroDemo extends StatelessWidget {
  const HeroDemo({super.key});

  static const _colors = [
    Colors.red, Colors.green, Colors.blue, Colors.orange,
    Colors.purple, Colors.teal,
  ];

  @override
  Widget build(BuildContext context) {
    return DemoPage(
      title: 'Hero animations',
      explanation:
          'Give a widget on screen A and its counterpart on screen B the same '
          'Hero tag. When you navigate, Flutter animates that element flying '
          'and resizing between the two — the classic thumbnail→detail '
          'transition, for free. Tap a tile.',
      child: GridView.count(
        crossAxisCount: 3,
        shrinkWrap: true, // sit inside the scrolling DemoPage
        physics: const NeverScrollableScrollPhysics(),
        mainAxisSpacing: 8,
        crossAxisSpacing: 8,
        children: [
          for (var i = 0; i < _colors.length; i++)
            GestureDetector(
              onTap: () => Navigator.push(
                context,
                MaterialPageRoute(
                  builder: (_) => _HeroDetail(color: _colors[i], tag: 'hero-$i'),
                ),
              ),
              child: Hero(
                tag: 'hero-$i', // must match the detail screen's tag
                child: Container(
                  decoration: BoxDecoration(
                    color: _colors[i],
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: const Icon(Icons.image, color: Colors.white),
                ),
              ),
            ),
        ],
      ),
    );
  }
}

class _HeroDetail extends StatelessWidget {
  const _HeroDetail({required this.color, required this.tag});
  final Color color;
  final String tag;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Hero detail')),
      body: Center(
        child: Hero(
          tag: tag, // same tag → animates from the grid tile
          child: Container(
            width: 250,
            height: 250,
            decoration: BoxDecoration(
              color: color,
              borderRadius: BorderRadius.circular(24),
            ),
            child: const Icon(Icons.image, color: Colors.white, size: 96),
          ),
        ),
      ),
    );
  }
}
