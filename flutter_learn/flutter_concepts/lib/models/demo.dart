import 'package:flutter/widgets.dart';

/// A single, self-contained concept demo.
///
/// Think of this like a route entry in React Router: a [title]/[subtitle] for
/// the list, and a [builder] that returns the screen widget when tapped.
@immutable
class Demo {
  const Demo({
    required this.title,
    required this.subtitle,
    required this.builder,
  });

  /// Short name shown in the home list and the demo's AppBar.
  final String title;

  /// One-line description of what the demo teaches.
  final String subtitle;

  /// Lazily builds the demo screen. We pass a builder (not a pre-built widget)
  /// so each demo is only constructed when the user actually opens it.
  final WidgetBuilder builder;
}

/// A named group of related demos, rendered as a section on the home screen.
@immutable
class DemoCategory {
  const DemoCategory({
    required this.name,
    required this.icon,
    required this.demos,
  });

  final String name;
  final IconData icon;
  final List<Demo> demos;
}
