# Lesson 1 — Dart for JS Devs

Dart is what you'd get if Java and JavaScript had a baby raised by TypeScript. You'll feel at home in ~30 minutes.

## Variables

```dart
var name = 'Ali';            // type inferred (String)
final age = 27;              // like JS const — can't reassign
const pi = 3.14;             // compile-time constant
String city = 'Lahore';      // explicit type
int? maybe;                  // nullable (defaults to null)
```

- `final` ≈ `const` in JS (runtime constant).
- `const` is stricter — known at compile time. Use it for literal values.
- **Null safety**: a variable is non-nullable by default. Add `?` to allow null.

## Types you'll use daily

```dart
String s = 'hi';
int n = 5;
double d = 3.14;
num x = 1;            // either int or double
bool ok = true;
List<int> nums = [1, 2, 3];           // like Array<number>
Map<String, int> ages = {'ali': 27};  // like Record<string, number>
Set<String> tags = {'a', 'b'};
dynamic anything = 'whatever';        // escape hatch — avoid
```

## Functions

```dart
int add(int a, int b) => a + b;       // arrow body for one-liners

String greet(String name, {String greeting = 'Hi', int? age}) {
  return '$greeting, $name${age != null ? " ($age)" : ""}';
}

greet('Ali');                         // Hi, Ali
greet('Ali', greeting: 'Hello');      // named args — VERY common in Flutter
```

Named args are the dominant calling convention in Flutter. Get used to `Widget(child: ..., padding: ...)` — every widget constructor looks like this.

## Classes

```dart
class User {
  final String name;
  final int age;

  const User({required this.name, required this.age});

  String greet() => 'Hi, I am $name';
}

final u = User(name: 'Ali', age: 27);   // no `new` needed
```

`required` means the named argument must be passed. `this.name` shorthand assigns the param to the field.

## Null safety in practice

```dart
String? maybeName;            // nullable
String name = maybeName!;     // assert non-null (throws if null)
String safe = maybeName ?? 'guest';   // default
maybeName?.toUpperCase();     // call only if non-null
```

The `!` operator is a footgun — it crashes at runtime if the value is null. Prefer `??` and `?.`.

## Async — same vibes as JS

```dart
Future<String> fetchName() async {
  await Future.delayed(Duration(seconds: 1));
  return 'Ali';
}

void main() async {
  final name = await fetchName();
  print(name);
}
```

`Future<T>` ≈ `Promise<T>`. `Stream<T>` ≈ async iterable / observable (used for things like websocket messages or auth state).

## String interpolation

```dart
final name = 'Ali';
print('Hello $name');         // simple
print('Hello ${name.toUpperCase()}');   // expression
```

## Collections — the cool parts

```dart
final nums = [1, 2, 3];
final doubled = nums.map((n) => n * 2).toList();
final evens   = nums.where((n) => n.isEven).toList();
final sum     = nums.fold(0, (acc, n) => acc + n);

// Spread + collection-if/for — used heavily in widget lists
final items = [
  'header',
  if (loggedIn) 'profile',
  ...otherItems,
  for (var i = 0; i < 3; i++) 'row $i',
];
```

That last block (`if`, `for`, `...` inside a list literal) shows up constantly in widget trees — it's how you conditionally render children.

## Try it

Save this as `scratch.dart` and run with `dart run scratch.dart`:

```dart
void main() async {
  final users = [
    {'name': 'Ali', 'age': 27},
    {'name': 'Sara', 'age': 24},
  ];

  for (final u in users) {
    print('${u['name']} is ${u['age']}');
  }
}
```

**Next:** [02 — Widgets fundamentals](02-widgets-fundamentals.md)
