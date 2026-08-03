import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import 'app.dart';
import 'theme/theme_controller.dart';

/// Entry point. `runApp` inflates the given widget and attaches it to the
/// screen — the Flutter equivalent of `ReactDOM.render(<App/>, root)`.
void main() {
  runApp(
    // ChangeNotifierProvider creates the ThemeController once and exposes it to
    // the whole widget tree below it. This is the `provider` package in action,
    // used here for a real feature (app theme) rather than a toy demo.
    ChangeNotifierProvider(
      create: (_) => ThemeController(),
      child: const ConceptsApp(),
    ),
  );
}
