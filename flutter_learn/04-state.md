# Lesson 4 — State

Three layers, in increasing complexity:

1. **Local state** — `setState` inside a `StatefulWidget`. ≈ `useState` in one component.
2. **Lifted state** — pass values + callbacks down through constructors. ≈ prop drilling.
3. **App-wide state** — a state-management library (Provider / Riverpod / Bloc). ≈ Redux / Zustand / Context.

Don't reach for layer 3 on day one. Most screens are happy with layers 1 and 2.

## Layer 1 — `setState`

```dart
class TodoToggle extends StatefulWidget {
  const TodoToggle({super.key});
  @override
  State<TodoToggle> createState() => _TodoToggleState();
}

class _TodoToggleState extends State<TodoToggle> {
  bool done = false;

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        Checkbox(
          value: done,
          onChanged: (v) => setState(() => done = v ?? false),
        ),
        Text(done ? 'Done' : 'Todo'),
      ],
    );
  }
}
```

Rules:
- Always call mutations inside `setState(() { ... })`. Mutating outside it won't rebuild.
- `setState` schedules a rebuild — don't call it in `build()`.
- Don't call it after `dispose()`. Guard with `if (mounted)` in async callbacks:

```dart
final data = await api.fetch();
if (!mounted) return;
setState(() => _data = data);
```

## Layer 2 — Lifting state

Same idea as React: parent owns state, passes down value + callback.

```dart
class CounterScreen extends StatefulWidget {
  const CounterScreen({super.key});
  @override
  State<CounterScreen> createState() => _CounterScreenState();
}

class _CounterScreenState extends State<CounterScreen> {
  int count = 0;

  @override
  Widget build(BuildContext context) {
    return Column(children: [
      CounterDisplay(count: count),
      CounterButton(onPressed: () => setState(() => count++)),
    ]);
  }
}

class CounterDisplay extends StatelessWidget {
  final int count;
  const CounterDisplay({super.key, required this.count});
  @override
  Widget build(BuildContext context) => Text('$count');
}

class CounterButton extends StatelessWidget {
  final VoidCallback onPressed;
  const CounterButton({super.key, required this.onPressed});
  @override
  Widget build(BuildContext context) =>
      ElevatedButton(onPressed: onPressed, child: const Text('+1'));
}
```

`VoidCallback` is just a typedef for `void Function()`.

## Layer 3 — When to reach for a library

You need shared state if:
- The same data is shown on 3+ screens (current user, cart, theme).
- You're prop-drilling more than 2 levels.
- State must survive when a screen is popped off the navigation stack.

**Recommended starter pick: `provider`** (simple, official-ish, low magic). Once comfortable, look at **Riverpod** (the spiritual successor).

### Provider, in one minute

`pubspec.yaml`:
```yaml
dependencies:
  provider: ^6.1.0
```

```dart
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

class CounterModel extends ChangeNotifier {
  int _count = 0;
  int get count => _count;

  void increment() {
    _count++;
    notifyListeners();      // tells subscribed widgets to rebuild
  }
}

void main() {
  runApp(
    ChangeNotifierProvider(
      create: (_) => CounterModel(),
      child: const MyApp(),
    ),
  );
}

class CounterText extends StatelessWidget {
  const CounterText({super.key});
  @override
  Widget build(BuildContext context) {
    final count = context.watch<CounterModel>().count;   // subscribe
    return Text('$count');
  }
}

class IncButton extends StatelessWidget {
  const IncButton({super.key});
  @override
  Widget build(BuildContext context) {
    return ElevatedButton(
      onPressed: () => context.read<CounterModel>().increment(),  // no rebuild
      child: const Text('+1'),
    );
  }
}
```

- `context.watch<T>()` — subscribe + rebuild on change. Use in `build()`.
- `context.read<T>()` — one-shot lookup, no subscription. Use in callbacks.

If you've used Zustand, this will feel familiar — there's a store you read from and methods that notify.

## Quick rules of thumb

- Start with `setState`. Promote to Provider/Riverpod when sharing.
- Keep state close to where it's used. Lifting too high = rebuilds the world on every change.
- Make models immutable when you can — replace, don't mutate. Helps with debuggability.

**Next:** [05 — Navigation](05-navigation.md)
