// Widget tests — render widgets in a headless test environment and interact
// with them. `pumpWidget` mounts a tree; `pump` advances frames; finders like
// find.text locate widgets to assert on or tap.
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:provider/provider.dart';

import 'package:flutter_concepts/app.dart';
import 'package:flutter_concepts/theme/theme_controller.dart';
import 'package:flutter_concepts/demos/widgets/stateless_stateful_demo.dart';

/// Mounts the full app the same way main() does (with the ThemeController).
Widget _wrapApp() => ChangeNotifierProvider(
      create: (_) => ThemeController(),
      child: const ConceptsApp(),
    );

void main() {
  testWidgets('home screen shows the title and categories', (tester) async {
    await tester.pumpWidget(_wrapApp());

    expect(find.text('Flutter Concepts'), findsOneWidget);
    // 'Dart language' is the first category, so it's built in the viewport.
    expect(find.text('Dart language'), findsWidgets);
    // The search field hint mentions the demo count.
    expect(find.textContaining('Search'), findsOneWidget);
  });

  testWidgets('search filters the catalog', (tester) async {
    await tester.pumpWidget(_wrapApp());

    await tester.enterText(find.byType(TextField).first, 'hero');
    await tester.pump();

    expect(find.text('Hero animations'), findsOneWidget);
    expect(find.text('Form validation'), findsNothing);
  });

  testWidgets('the stateful counter increments on tap', (tester) async {
    // Pump just the one demo in a minimal app to test it in isolation.
    await tester.pumpWidget(const MaterialApp(home: StatelessStatefulDemo()));

    expect(find.text('0'), findsOneWidget);
    await tester.tap(find.byIcon(Icons.add));
    await tester.pump();
    expect(find.text('1'), findsOneWidget);
  });
}
