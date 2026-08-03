import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../shared/demo_page.dart';
import '../../theme/theme_controller.dart';

/// Theming & dark mode. This demo drives the REAL app theme through the
/// ThemeController provided at the app root — toggling here changes the whole
/// app, proving how a ColorScheme flows down to every widget.
class ThemingDemo extends StatelessWidget {
  const ThemingDemo({super.key});

  @override
  Widget build(BuildContext context) {
    final controller = context.watch<ThemeController>();
    final scheme = Theme.of(context).colorScheme;

    // A ColorScheme is a set of named roles, not raw colors. You reference
    // roles (primary, surface, error…) and the theme supplies the right value
    // for light or dark automatically.
    final roles = <(String, Color, Color)>[
      ('primary', scheme.primary, scheme.onPrimary),
      ('secondary', scheme.secondary, scheme.onSecondary),
      ('tertiary', scheme.tertiary, scheme.onTertiary),
      ('error', scheme.error, scheme.onError),
      ('surface', scheme.surface, scheme.onSurface),
      ('primaryContainer', scheme.primaryContainer, scheme.onPrimaryContainer),
    ];

    return DemoPage(
      title: 'Theming & dark mode',
      explanation:
          'ThemeData (via ColorScheme.fromSeed) generates a full palette from '
          'one seed color. Widgets read named ROLES (primary, surface, error) '
          'rather than hard-coded colors, so light/dark "just works". The '
          'switch below flips the entire app\'s theme via a ChangeNotifier.',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          SwitchListTile(
            title: const Text('Dark mode'),
            subtitle: const Text('Toggles ThemeController for the whole app'),
            value: controller.isDark,
            onChanged: (_) => controller.toggle(),
            secondary: Icon(controller.isDark ? Icons.dark_mode : Icons.light_mode),
          ),
          const SizedBox(height: 8),
          Text('ColorScheme roles',
              style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          for (final (name, bg, fg) in roles)
            Container(
              margin: const EdgeInsets.only(bottom: 6),
              padding: const EdgeInsets.all(14),
              decoration: BoxDecoration(
                color: bg,
                borderRadius: BorderRadius.circular(8),
              ),
              child: Text(name, style: TextStyle(color: fg)),
            ),
        ],
      ),
    );
  }
}
