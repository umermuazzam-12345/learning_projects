# Flutter Roadmap (for a MERN dev)

You already know how to build UIs that fetch data, manage state, and render lists. Flutter is the same mental model with different vocabulary. This series gets you to the point where you can read and contribute to a real Flutter app.

## Mental map: MERN → Flutter

| MERN / React            | Flutter / Dart                        |
|-------------------------|---------------------------------------|
| JavaScript / TypeScript | Dart                                  |
| `package.json`          | `pubspec.yaml`                        |
| `npm install`           | `flutter pub get`                     |
| `npm run dev`           | `flutter run`                         |
| Component               | Widget                                |
| JSX                     | Widget tree (Dart constructor calls)  |
| Function component      | `StatelessWidget`                     |
| Class with state        | `StatefulWidget` + `State<T>`         |
| `useState`              | `setState(() { ... })`                |
| `useEffect`             | `initState`, `didChangeDependencies`, `dispose` |
| `Promise<T>`            | `Future<T>`                           |
| `async / await`         | `async / await` (same keywords)       |
| `fetch` / `axios`       | `http` package or `dio`               |
| React Router            | `Navigator`, `go_router`              |
| Redux / Zustand         | Provider, Riverpod, Bloc              |
| `localStorage`          | `shared_preferences`                  |
| CSS / styled-components | Widget properties + `ThemeData`       |
| `console.log`           | `print()` / `debugPrint()`            |

## Lesson order

1. [Dart for JS devs](01-dart-for-js-devs.md) — syntax, types, null safety, async.
2. [Widgets fundamentals](02-widgets-fundamentals.md) — the widget tree, Stateless vs Stateful.
3. [Layouts](03-layouts.md) — Row, Column, Container, Flex, Stack.
4. [State](04-state.md) — `setState`, lifting state, when to reach for Provider/Riverpod.
5. [Navigation](05-navigation.md) — pushing routes, passing data, named routes.
6. [Async & HTTP](06-async-and-http.md) — `Future`, `FutureBuilder`, calling REST APIs.
7. [Forms & input](07-forms-and-input.md) — `TextField`, controllers, validation.
8. [Project structure](08-project-structure.md) — what a real Flutter repo looks like.
9. [Next steps](09-next-steps.md) — packages to know, debugging, what to learn after.

## Prereq install (one-time)

- Install Flutter SDK: <https://docs.flutter.dev/get-started/install/windows>
- Add `flutter` to PATH, then run `flutter doctor` to fix any missing pieces (Android Studio / VS Code plugin / device).
- Editor: VS Code with the **Flutter** + **Dart** extensions is the smoothest path coming from web dev.

Verify:
```bash
flutter --version
flutter doctor
flutter create hello_flutter
cd hello_flutter
flutter run
```
