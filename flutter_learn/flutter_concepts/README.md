# flutter_concepts

A hands-on **Flutter concept gallery** — one app that demonstrates every
essential Flutter concept as a separate, runnable, heavily-commented demo
screen. Built as a learning companion for a JS/React developer: the comments
constantly map Flutter ideas back to their React/JS equivalents.

Open the app, browse the categorized home screen, and tap any concept to see it
live. Every demo source file is written to be **read** as much as run — the
comments are the lesson.

## Running it

Flutter isn't on your PATH, so invoke it by full path:

```powershell
cd c:\Users\PERA\Desktop\learning\flutter_learn\flutter_concepts

# fetch packages
C:\Users\PERA\flutter\bin\flutter.bat pub get

# run on Windows desktop (fastest to iterate, no emulator needed)
C:\Users\PERA\flutter\bin\flutter.bat run -d windows

# ...or pick a device interactively
C:\Users\PERA\flutter\bin\flutter.bat run
```

> **Windows note:** this app uses plugins (shared_preferences). Building for
> Windows desktop requires **Developer Mode** so Flutter can create symlinks.
> If `flutter run -d windows` complains, run `start ms-settings:developers` and
> turn Developer Mode on. Running on an Android device/emulator needs no such
> step.

Two demos need an **internet connection**: *HTTP & JSON* (fetches a REST API).

## How it's organized

The app is **data-driven**: [`lib/catalog.dart`](lib/catalog.dart) is the single
list of categories and demos, and [`lib/home_screen.dart`](lib/home_screen.dart)
just renders it. Adding a new concept = write a demo widget + add one entry to
the catalog.

```
lib/
  main.dart                 entry point; wires up the provider for theming
  app.dart                  the root MaterialApp (light/dark theme)
  catalog.dart              ← the master list of every demo (start here)
  home_screen.dart          searchable, categorized index
  models/demo.dart          the Demo / DemoCategory data model
  theme/theme_controller.dart   ChangeNotifier driving app-wide dark mode
  shared/demo_page.dart     reusable scaffold + explanation callout
  demos/<category>/...      one file per concept (the lessons)
test/                       unit + widget test examples
```

## Concept map

| Concept | Demo file |
|--------|-----------|
| Dart: types, null safety, records, patterns | `demos/dart/dart_basics_demo.dart` |
| Future, async/await, Streams | `demos/dart/async_demo.dart` |
| Stateless vs Stateful | `demos/widgets/stateless_stateful_demo.dart` |
| Buttons, chips, badges, indicators | `demos/widgets/common_widgets_demo.dart` |
| Row/Column, Expanded, Spacer | `demos/layout/row_column_demo.dart` |
| Container & BoxDecoration | `demos/layout/container_demo.dart` |
| Stack & Positioned | `demos/layout/stack_demo.dart` |
| Wrap & FilterChips | `demos/layout/wrap_demo.dart` |
| ListView (lazy, dismiss, refresh) | `demos/layout/listview_demo.dart` |
| GridView | `demos/layout/gridview_demo.dart` |
| Slivers & SliverAppBar | `demos/layout/slivers_demo.dart` |
| Responsive (LayoutBuilder/MediaQuery) | `demos/layout/responsive_demo.dart` |
| Theming & dark mode | `demos/theming/theming_demo.dart` |
| Typography & rich text | `demos/theming/text_styles_demo.dart` |
| setState & lifting state | `demos/state/setstate_demo.dart` |
| ValueNotifier | `demos/state/value_notifier_demo.dart` |
| InheritedWidget (≈ React Context) | `demos/state/inherited_widget_demo.dart` |
| ChangeNotifier | `demos/state/change_notifier_demo.dart` |
| provider package | `demos/state/provider_demo.dart` |
| Navigator push/pop + results | `demos/navigation/navigation_basics_demo.dart` |
| Named routes / onGenerateRoute | `demos/navigation/named_routes_demo.dart` |
| Tabs, Drawer, BottomNav | `demos/navigation/tabs_drawer_demo.dart` |
| FutureBuilder | `demos/async/future_builder_demo.dart` |
| StreamBuilder | `demos/async/stream_builder_demo.dart` |
| HTTP + JSON parsing | `demos/async/http_demo.dart` |
| TextField & controllers | `demos/forms/textfield_demo.dart` |
| Form validation | `demos/forms/form_validation_demo.dart` |
| Implicit animations | `demos/animation/implicit_animation_demo.dart` |
| Explicit animations | `demos/animation/explicit_animation_demo.dart` |
| Hero transitions | `demos/animation/hero_demo.dart` |
| Gestures & drag-and-drop | `demos/gestures/gestures_demo.dart` |
| Persistence (shared_preferences) | `demos/persistence/shared_prefs_demo.dart` |
| Widget lifecycle | `demos/lifecycle/lifecycle_demo.dart` |
| Cupertino / adaptive | `demos/adaptive/cupertino_demo.dart` |

## Suggested learning path

1. **Dart language** → **Widgets** → **Layout** — the foundation.
2. **State management** in order (setState → ValueNotifier → InheritedWidget →
   ChangeNotifier → provider). Each builds on the previous; the provider demo
   reuses the exact `CartModel` from the ChangeNotifier demo so you can see what
   the package removes.
3. **Navigation**, **Async & data**, **Forms** — the bread and butter of real apps.
4. **Animation**, **Interaction**, **Platform & lifecycle** — polish & depth.

## Practice ideas

- Add a new demo: create `demos/<cat>/my_demo.dart` and one `catalog.dart` entry.
- Swap the provider theme for a `ValueNotifier<ThemeMode>` and feel the difference.
- Wire the HTTP demo's posts into a detail screen using *Navigation basics*.
- Persist the selected theme with shared_preferences so it survives restarts.

## Tests

```powershell
C:\Users\PERA\flutter\bin\flutter.bat test
```

- `test/cart_model_test.dart` — a **unit test** (pure Dart, no UI).
- `test/widget_test.dart` — **widget tests** (render, search, tap, assert).
