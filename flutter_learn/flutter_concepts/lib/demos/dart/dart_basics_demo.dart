import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// Pure-Dart language tour, surfaced in the UI. Coming from JS/TS, most of this
/// will feel familiar; the comments call out where Dart differs.
class DartBasicsDemo extends StatelessWidget {
  const DartBasicsDemo({super.key});

  @override
  Widget build(BuildContext context) {
    // Each entry runs a tiny snippet and reports the result as a string so you
    // can SEE the language feature, not just read about it.
    final samples = <(String, String)>[
      ('Variables & types', _variables()),
      ('Null safety', _nullSafety()),
      ('Collections', _collections()),
      ('Records (Dart 3)', _records()),
      ('Pattern matching (Dart 3)', _patterns()),
      ('Classes & enums', _classes()),
      ('Higher-order functions', _functions()),
    ];

    return DemoPage(
      title: 'Dart basics',
      explanation:
          'Dart is statically typed with sound null safety. The keywords '
          '(async/await, classes, arrow functions) mirror JS/TS — the big new '
          'ideas are non-nullable-by-default types, records, and pattern '
          'matching. Each card below runs real code and prints the result.',
      child: Column(
        children: [
          for (final (label, result) in samples)
            Card(
              child: ListTile(
                title: Text(label),
                subtitle: Text(result),
                leading: const Icon(Icons.code),
              ),
            ),
        ],
      ),
    );
  }

  // `var` infers, `final` is run-time constant, `const` is compile-time const.
  // Types are written after-the-name only in declarations like `int x`.
  String _variables() {
    var inferred = 42; // inferred as int
    const pi = 3.14; // compile-time constant
    final now = DateTime(2026, 1, 1); // runtime constant
    String name = 'Dart';
    return 'inferred=$inferred, pi=$pi, name=$name, year=${now.year}';
  }

  // The `?` makes a type nullable. Without it, the value can never be null —
  // the compiler enforces it, eliminating a whole class of bugs. We look the
  // value up in a map (which returns null for a missing key) so it is genuinely
  // unknown at compile time.
  String _nullSafety() {
    final config = {'theme': 'dark'};
    String? maybe = config['missing']; // null — key absent
    final length = maybe?.length ?? 0; // null-aware access + default
    maybe ??= 'fallback'; // assign only if currently null
    return 'maybe=$maybe, safeLength=$length';
  }

  String _collections() {
    final list = [1, 2, 3];
    final set = <int>{1, 2, 3}; // a Set: unordered, unique elements
    final map = {'a': 1, 'b': 2};
    // Spread + collection-if/for build collections declaratively.
    final combined = [0, ...list, if (list.length > 2) 99, for (final n in list) n * 10];
    return 'list=$list set=$set map=$map combined=$combined';
  }

  // Records are lightweight, anonymous, immutable tuples — like returning an
  // object literal in JS, but typed and without naming a class.
  String _records() {
    (String, int) parse() => ('age', 30); // positional record
    ({String city, int zip}) location() => (city: 'NYC', zip: 10001); // named
    final (label, value) = parse(); // destructuring
    final loc = location();
    return '$label=$value, city=${loc.city}, zip=${loc.zip}';
  }

  // `switch` expressions + patterns replace long if/else chains.
  String _patterns() {
    String describe(Object x) => switch (x) {
          0 => 'zero',
          int n when n < 0 => 'negative',
          int() => 'positive int',
          String s => 'string of length ${s.length}',
          _ => 'something else',
        };
    return '${describe(0)}, ${describe(-5)}, ${describe('hi')}';
  }

  String _classes() {
    final c = _Color.green;
    final all = _Color.values.map((e) => e.name).join('/'); // red/green/blue
    final p = _Point(2, 3);
    return 'enum=${c.name} (of $all), point=$p, isOrigin=${p.isOrigin}';
  }

  // Functions are first-class: pass them around, return them, store in vars.
  String _functions() {
    final nums = [1, 2, 3, 4, 5];
    final evens = nums.where((n) => n.isEven).toList();
    final doubled = nums.map((n) => n * 2).toList();
    final sum = nums.fold<int>(0, (acc, n) => acc + n);
    return 'evens=$evens, doubled=$doubled, sum=$sum';
  }
}

enum _Color { red, green, blue }

/// A small class showing a positional constructor, a getter, and a custom
/// `toString`. `final` fields make instances immutable.
class _Point {
  const _Point(this.x, this.y);
  final int x;
  final int y;
  bool get isOrigin => x == 0 && y == 0;

  @override
  String toString() => '($x, $y)';
}
