# Lesson 2 — Widgets Fundamentals

> **Everything is a widget.** Buttons, padding, alignment, even a route's transition — all widgets. Composition is the whole game.

## A "Hello World" Flutter app

```dart
import 'package:flutter/material.dart';

void main() => runApp(const MyApp());

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Hello',
      home: Scaffold(
        appBar: AppBar(title: const Text('Hello Flutter')),
        body: const Center(child: Text('Hi, Ali!')),
      ),
    );
  }
}
```

Mental map:
- `runApp` ≈ `ReactDOM.render`.
- `MaterialApp` ≈ root `<App>` providing theme/router context.
- `Scaffold` ≈ a page layout with slots: appBar, body, FAB, drawer, bottomNavigationBar.
- `Text`, `Center`, `Column` — primitive widgets you compose like JSX.

## Stateless vs Stateful

### StatelessWidget — like a function component without `useState`

```dart
class Greeting extends StatelessWidget {
  final String name;
  const Greeting({super.key, required this.name});

  @override
  Widget build(BuildContext context) {
    return Text('Hello, $name');
  }
}
```

Use when the UI is a pure function of its props (constructor args).

### StatefulWidget — when the widget owns mutable state

```dart
class Counter extends StatefulWidget {
  const Counter({super.key});

  @override
  State<Counter> createState() => _CounterState();
}

class _CounterState extends State<Counter> {
  int count = 0;

  void _increment() {
    setState(() {        // tells Flutter to rebuild
      count++;
    });
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        Text('Count: $count'),
        ElevatedButton(onPressed: _increment, child: const Text('+1')),
      ],
    );
  }
}
```

Why two classes? The `StatefulWidget` itself is **immutable** (it's just config); the `State` object is what persists across rebuilds. Don't worry about it — just follow the pattern.

`setState` ≈ `useState`'s setter. After it runs, `build()` is called again.

## Lifecycle (StatefulWidget)

| Method                     | React analogue                |
|----------------------------|-------------------------------|
| `initState()`              | `useEffect(() => ..., [])`    |
| `didChangeDependencies()`  | reacting to context changes   |
| `build()`                  | render                        |
| `didUpdateWidget(old)`     | `componentDidUpdate`          |
| `dispose()`                | cleanup in `useEffect` return |

```dart
@override
void initState() {
  super.initState();
  // run once: subscribe, fetch initial data, etc.
}

@override
void dispose() {
  // unsubscribe, dispose controllers, cancel timers
  super.dispose();
}
```

## The `key` parameter

`Key` ≈ React's `key` prop, but more powerful. For lesson 2 just always accept `super.key` in your constructors and forget about it. You'll meet `ValueKey`, `GlobalKey` later.

## `BuildContext`

`context` is your widget's location in the tree. You'll use it to:
- Look up theme: `Theme.of(context).colorScheme.primary`
- Look up media: `MediaQuery.of(context).size.width`
- Navigate: `Navigator.of(context).push(...)`
- Show snackbars/dialogs: `ScaffoldMessenger.of(context).showSnackBar(...)`

It's like React Context's `useContext`, but for the widget tree.

## Composition example

```dart
Widget build(BuildContext context) {
  return Padding(
    padding: const EdgeInsets.all(16),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text('Profile', style: TextStyle(fontSize: 24)),
        const SizedBox(height: 8),
        Text('Logged in as ${user.name}'),
        const SizedBox(height: 16),
        ElevatedButton(
          onPressed: () {},
          child: const Text('Logout'),
        ),
      ],
    ),
  );
}
```

Notice: there's no CSS file. Spacing (`Padding`, `SizedBox`), typography (`TextStyle`), and color all come from widget props.

**Next:** [03 — Layouts](03-layouts.md)
