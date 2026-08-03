# Lesson 8 — Project Structure

What you'll see when you `flutter create my_app`:

```
my_app/
├── android/             # native Android project
├── ios/                 # native iOS project
├── web/                 # web build target
├── windows/ macos/ linux/  # desktop targets
├── lib/                 # ⭐ your Dart code lives here
│   └── main.dart
├── test/                # widget + unit tests
├── assets/              # images, fonts (you create this)
├── pubspec.yaml         # ⭐ package.json equivalent
├── pubspec.lock         # like package-lock.json
└── analysis_options.yaml  # linter rules (like ESLint config)
```

You will spend 95% of your time inside `lib/`. The native folders only matter when configuring permissions, signing, or platform plugins.

## pubspec.yaml — your package.json

```yaml
name: my_app
description: A new Flutter project.
publish_to: "none"
version: 1.0.0+1                # 1.0.0 is semver, +1 is build number

environment:
  sdk: ^3.4.0

dependencies:
  flutter:
    sdk: flutter
  http: ^1.2.0
  provider: ^6.1.0
  go_router: ^14.0.0

dev_dependencies:
  flutter_test:
    sdk: flutter
  flutter_lints: ^4.0.0

flutter:
  uses-material-design: true
  assets:
    - assets/images/
  fonts:
    - family: Inter
      fonts:
        - asset: assets/fonts/Inter-Regular.ttf
        - asset: assets/fonts/Inter-Bold.ttf
          weight: 700
```

After editing: `flutter pub get` (auto-runs in VS Code on save).

Find packages on **<https://pub.dev>** — same role as npmjs.com.

## How to organize `lib/` for a real app

A pragmatic feature-first layout:

```
lib/
├── main.dart                 # runApp + MaterialApp + router
├── app/
│   ├── theme.dart            # ThemeData, colors, text styles
│   └── router.dart           # go_router config
├── core/
│   ├── api_client.dart       # dio/http client + interceptors
│   ├── env.dart              # API base URL, flags
│   └── errors.dart
├── models/
│   ├── user.dart
│   └── post.dart
├── services/
│   ├── auth_service.dart
│   └── posts_service.dart
├── features/
│   ├── auth/
│   │   ├── login_screen.dart
│   │   └── auth_provider.dart
│   ├── home/
│   │   └── home_screen.dart
│   └── posts/
│       ├── posts_screen.dart
│       ├── post_detail_screen.dart
│       └── posts_provider.dart
└── widgets/                  # cross-feature reusable widgets
    ├── primary_button.dart
    └── loading_view.dart
```

Coming from MERN, the analogue: `lib/` ≈ `src/`, `features/` ≈ feature folders, `services/` ≈ API client modules, `widgets/` ≈ shared UI components.

## Useful CLI commands

```bash
flutter create my_app          # scaffold
flutter pub get                # install deps
flutter pub add http           # add a dep
flutter pub upgrade            # upgrade
flutter run                    # run on connected device / simulator
flutter run -d chrome          # run on web
flutter build apk              # release Android build
flutter build ios              # release iOS build (mac only)
flutter analyze                # lint
flutter test                   # run tests
flutter clean                  # nuke build/ — fix weird build errors
```

## Hot reload vs hot restart

- **Hot reload** (`r` in terminal, save in IDE) — keeps state, re-runs `build()`. Fast feedback for UI tweaks.
- **Hot restart** (`R`) — restarts the app, loses state. Needed when you change `main()`, top-level `const` data, or some lifecycle code.
- **Stop & rerun** — needed when you add a native dependency or change `pubspec.yaml` significantly.

This is one of Flutter's killer features — UI iteration feels closer to a hot-reloading React dev server than to native iOS/Android.

## Linting & formatting

- `analysis_options.yaml` has the lint rules — turn on more in `linter.rules:` to catch issues early.
- `dart format .` — like Prettier. Run it in CI.
- VS Code "format on save" works out of the box once the Dart extension is installed.

**Next:** [09 — Next steps](09-next-steps.md)
