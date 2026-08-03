# Lesson 5 — Navigation

Flutter ships with `Navigator`, which is a stack of routes. Push to go forward, pop to go back. There's also `go_router` (declarative URLs, deep links) which most production apps end up using — covered briefly at the end.

## Imperative navigation (built-in)

### Push a new screen

```dart
ElevatedButton(
  onPressed: () {
    Navigator.push(
      context,
      MaterialPageRoute(builder: (_) => const DetailScreen()),
    );
  },
  child: const Text('Open detail'),
)
```

### Pop back

```dart
Navigator.pop(context);
```

### Pass data forward

Just pass it through the constructor:

```dart
Navigator.push(
  context,
  MaterialPageRoute(builder: (_) => DetailScreen(productId: 42)),
);
```

```dart
class DetailScreen extends StatelessWidget {
  final int productId;
  const DetailScreen({super.key, required this.productId});
  ...
}
```

### Get a result back

```dart
final result = await Navigator.push<bool>(
  context,
  MaterialPageRoute(builder: (_) => const ConfirmScreen()),
);
// inside ConfirmScreen:
Navigator.pop(context, true);
```

`push` returns a `Future<T?>` that resolves when the pushed screen pops. Familiar pattern — like awaiting a modal.

### Replace / clear stack

```dart
Navigator.pushReplacement(context, MaterialPageRoute(builder: (_) => const Home()));
Navigator.pushAndRemoveUntil(
  context,
  MaterialPageRoute(builder: (_) => const Home()),
  (route) => false,   // remove everything below
);
```

Use `pushReplacement` after login (don't let the user "back" into the login screen).

## Named routes

Set them up once in `MaterialApp`:

```dart
MaterialApp(
  initialRoute: '/',
  routes: {
    '/': (_) => const HomeScreen(),
    '/profile': (_) => const ProfileScreen(),
    '/settings': (_) => const SettingsScreen(),
  },
)
```

Then:

```dart
Navigator.pushNamed(context, '/profile');
```

Fine for small apps. Awkward for routes with parameters (`/users/:id`).

## go_router (recommended for real apps)

`pubspec.yaml`:
```yaml
dependencies:
  go_router: ^14.0.0
```

```dart
final _router = GoRouter(
  routes: [
    GoRoute(path: '/', builder: (_, __) => const HomeScreen()),
    GoRoute(
      path: '/users/:id',
      builder: (_, state) => UserScreen(id: state.pathParameters['id']!),
    ),
    GoRoute(path: '/login', builder: (_, __) => const LoginScreen()),
  ],
  redirect: (context, state) {
    final loggedIn = AuthService.instance.isLoggedIn;
    if (!loggedIn && state.matchedLocation != '/login') return '/login';
    return null;
  },
);

class App extends StatelessWidget {
  const App({super.key});
  @override
  Widget build(BuildContext context) {
    return MaterialApp.router(routerConfig: _router);
  }
}

// Navigate:
context.go('/users/42');     // replace
context.push('/settings');   // push
context.pop();
```

Mental model: this is React Router for Flutter — declarative routes, URL params, redirects, and deep links all in one place.

## Tabs and bottom navigation

For tab-style apps use `Scaffold` + `BottomNavigationBar` (or `NavigationBar` for Material 3) and swap the body. Each tab can hold its own `Navigator` for nested navigation. `go_router` has `StatefulShellRoute` for this — worth learning once you have a tab layout requirement.

**Next:** [06 — Async & HTTP](06-async-and-http.md)
