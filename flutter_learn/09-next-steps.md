# Lesson 9 — Next Steps

You have enough to read and contribute to a Flutter codebase. Here's what to layer on next, in roughly the order you'll need it.

## Packages worth knowing

| Need                        | Package                          | Notes                              |
|-----------------------------|----------------------------------|------------------------------------|
| HTTP                        | `dio`                            | axios-style, interceptors, retries |
| State management            | `flutter_riverpod`               | modern, type-safe; the next step beyond `provider` |
| Routing                     | `go_router`                      | declarative, deep links            |
| Local key/value storage     | `shared_preferences`             | localStorage equivalent            |
| Secure storage (tokens)     | `flutter_secure_storage`         | keychain / keystore                |
| Local database              | `drift` or `isar`                | SQL / NoSQL                        |
| Auth                        | `firebase_auth`                  | if using Firebase                  |
| Image loading & caching     | `cached_network_image`           | drop-in for `Image.network`        |
| JSON code-gen               | `json_serializable` + `build_runner` | skip the boilerplate `fromJson` |
| Forms helpers               | `flutter_form_builder`           | optional sugar                     |
| Env files                   | `flutter_dotenv`                 | `.env` support                     |
| Date utils                  | `intl`                           | formatting + i18n                  |

Add with `flutter pub add <name>`.

## Things you haven't seen yet but will

- **`Scaffold`'s extras** — `drawer`, `bottomNavigationBar`, `floatingActionButton`, `bottomSheet`.
- **`MediaQuery` / `LayoutBuilder`** — responsive layouts (different sizing for phone vs tablet).
- **Animations** — `AnimatedContainer`, `Hero` transitions, `AnimationController` for custom tweens.
- **`InheritedWidget`** — the primitive most state libraries are built on. You won't write one often, but knowing it exists demystifies `Theme.of(context)`.
- **Platform channels** — calling Android/iOS native code from Dart. Only if you need a native API no plugin covers.
- **`flutter_gen`** — type-safe access to assets (no more typo-prone `'assets/images/logo.png'` strings).

## Debugging toolkit

- **`debugPrint('...')`** — like `console.log`. Truncation-safe.
- **Flutter DevTools** — open from VS Code "Open DevTools" or run `flutter pub global run devtools`. Tabs you'll use:
  - **Widget Inspector** — pick a widget on the device, see its tree + properties.
  - **Performance** — frame timing.
  - **Network** — see HTTP traffic.
  - **Memory** — leaks.
- **`flutter analyze`** — catches a lot before runtime.
- **Yellow-and-black overflow stripes** — a layout child is bigger than its parent. Wrap in `Expanded`/`Flexible` or constrain its size.
- **"setState() called after dispose()"** — async callback fired after screen popped. Guard with `if (!mounted) return;`.

## Testing (quick taste)

```dart
// test/counter_test.dart
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  testWidgets('counter increments', (tester) async {
    await tester.pumpWidget(const MaterialApp(home: Counter()));
    expect(find.text('0'), findsOneWidget);
    await tester.tap(find.byIcon(Icons.add));
    await tester.pump();
    expect(find.text('1'), findsOneWidget);
  });
}
```

`flutter test` runs them. There's also `integration_test` for end-to-end on a real device.

## A sensible path through the next month

1. Build a tiny app for yourself — a notes app or a todo app — using only `setState` and `ListView`.
2. Add HTTP — fetch from a public API (`jsonplaceholder.typicode.com`) and render with `FutureBuilder`.
3. Add navigation — detail screen on tap, back button works.
4. Add a form — create/edit a record. Wire validation.
5. Refactor to `provider` — share user/auth state across screens.
6. Switch routing to `go_router`. Add a redirect-on-not-logged-in.
7. Try `riverpod` on a small feature, decide if you prefer it.
8. Read one production-grade open-source Flutter app for taste. Good ones: <https://github.com/flutter/samples>, the Riverpod docs example apps.

## Official docs that are actually good

- **Flutter codelabs** — <https://docs.flutter.dev/codelabs>. The "Write your first Flutter app" one is high quality.
- **Widget catalog** — <https://docs.flutter.dev/ui/widgets>. Bookmark this.
- **Effective Dart** — <https://dart.dev/effective-dart>. Style guide.
- **pub.dev** — <https://pub.dev>. Package search.

You're now past the "how do I render anything" phase. From here it's pattern recognition — most real screens are some combination of the things in lessons 2–7.

Good luck with the app.
