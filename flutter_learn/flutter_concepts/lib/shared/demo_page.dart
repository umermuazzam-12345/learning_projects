import 'package:flutter/material.dart';

/// Reusable scaffold for every demo screen.
///
/// Keeps the demos focused on the concept they teach instead of re-writing
/// AppBar + padding + an explanation box each time. Pass a [title], an
/// [explanation] (the "why am I looking at this" blurb), and the [child].
class DemoPage extends StatelessWidget {
  const DemoPage({
    super.key,
    required this.title,
    required this.explanation,
    required this.child,
    this.scrollable = true,
    this.padding = const EdgeInsets.all(16),
  });

  final String title;
  final String explanation;
  final Widget child;

  /// Most demos are short and benefit from being scrollable on small screens.
  /// Demos that manage their own scrolling (ListView, slivers) set this false.
  final bool scrollable;
  final EdgeInsets padding;

  @override
  Widget build(BuildContext context) {
    final content = Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        ConceptNote(explanation),
        const SizedBox(height: 16),
        child,
      ],
    );

    return Scaffold(
      appBar: AppBar(title: Text(title)),
      body: scrollable
          ? SingleChildScrollView(padding: padding, child: content)
          : Padding(padding: padding, child: content),
    );
  }
}

/// A small "callout" card used to explain what a demo is showing. Reusable so
/// every explanation looks the same.
class ConceptNote extends StatelessWidget {
  const ConceptNote(this.text, {super.key, this.icon = Icons.lightbulb_outline});

  final String text;
  final IconData icon;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Card(
      color: scheme.secondaryContainer,
      margin: EdgeInsets.zero,
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(icon, color: scheme.onSecondaryContainer),
            const SizedBox(width: 12),
            Expanded(
              child: Text(
                text,
                style: TextStyle(color: scheme.onSecondaryContainer),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
