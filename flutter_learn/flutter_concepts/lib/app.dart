import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import 'home_screen.dart';
import 'theme/theme_controller.dart';

/// Root widget. Owns the single [MaterialApp] for the whole app.
///
/// `context.watch<ThemeController>()` subscribes this widget to the controller:
/// whenever the user toggles dark mode anywhere in the app, [notifyListeners]
/// fires and only this builder re-runs, swapping `themeMode`.
class ConceptsApp extends StatelessWidget {
  const ConceptsApp({super.key});

  @override
  Widget build(BuildContext context) {
    final themeMode = context.watch<ThemeController>().mode;

    return MaterialApp(
      title: 'Flutter Concepts',
      debugShowCheckedModeBanner: false,
      theme: AppThemes.light,
      darkTheme: AppThemes.dark,
      themeMode: themeMode,
      home: const HomeScreen(),
    );
  }
}
