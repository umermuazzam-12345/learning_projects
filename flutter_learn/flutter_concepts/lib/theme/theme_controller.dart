import 'package:flutter/material.dart';

/// App-wide light/dark mode controller.
///
/// This is a real, working example of the `ChangeNotifier` pattern that the
/// state-management demos talk about. It holds a piece of state ([mode]) and
/// calls [notifyListeners] whenever that state changes. Any widget listening
/// (via `provider`'s `Consumer`/`context.watch`) rebuilds automatically.
///
/// React analogy: this is your global store + dispatch. `notifyListeners()`
/// is the "re-render subscribers" signal.
class ThemeController extends ChangeNotifier {
  ThemeMode _mode = ThemeMode.system;

  ThemeMode get mode => _mode;

  bool get isDark => _mode == ThemeMode.dark;

  /// Flip between light and dark explicitly (ignores system for clarity).
  void toggle() {
    _mode = _mode == ThemeMode.dark ? ThemeMode.light : ThemeMode.dark;
    notifyListeners();
  }

  void setMode(ThemeMode mode) {
    if (mode == _mode) return;
    _mode = mode;
    notifyListeners();
  }
}

/// Centralized theme definitions. Both themes are generated from a single seed
/// color via [ColorScheme.fromSeed], the modern Material 3 way to get a
/// cohesive, accessible palette for free.
class AppThemes {
  static const _seed = Color(0xFF6750A4); // Material "baseline" purple.

  static ThemeData get light => ThemeData(
        useMaterial3: true,
        colorScheme: ColorScheme.fromSeed(seedColor: _seed),
        appBarTheme: const AppBarTheme(centerTitle: true),
      );

  static ThemeData get dark => ThemeData(
        useMaterial3: true,
        colorScheme: ColorScheme.fromSeed(
          seedColor: _seed,
          brightness: Brightness.dark,
        ),
        appBarTheme: const AppBarTheme(centerTitle: true),
      );
}
