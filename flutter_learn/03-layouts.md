# Lesson 3 — Layouts

In CSS you fight with `display: flex`, `position: absolute`, and margins. In Flutter you compose layout widgets. These five carry 90% of the load.

## Row & Column — flexbox, basically

```dart
Column(
  mainAxisAlignment: MainAxisAlignment.center,        // vertical alignment
  crossAxisAlignment: CrossAxisAlignment.stretch,     // horizontal
  children: const [
    Text('Hello'),
    SizedBox(height: 8),
    Text('World'),
  ],
)
```

- `Column` lays children top-to-bottom. Main axis = vertical.
- `Row` lays children left-to-right. Main axis = horizontal.
- `mainAxisAlignment`: `start | center | end | spaceBetween | spaceAround | spaceEvenly`.
- `crossAxisAlignment`: `start | center | end | stretch`.

Equivalent CSS:

```css
display: flex;
flex-direction: column;          /* Column */
justify-content: center;         /* mainAxisAlignment */
align-items: stretch;            /* crossAxisAlignment */
```

## Expanded & Flexible — `flex: 1`

```dart
Row(
  children: [
    Expanded(flex: 2, child: Container(color: Colors.red)),
    Expanded(flex: 1, child: Container(color: Colors.blue)),
  ],
)
```

`Expanded(flex: n)` ≈ `flex: n`. `Flexible` is the same but doesn't force the child to fill — useful when the child has its own preferred size.

## Container — the styled `<div>`

```dart
Container(
  width: 200,
  height: 80,
  margin: const EdgeInsets.all(8),
  padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
  decoration: BoxDecoration(
    color: Colors.amber.shade100,
    borderRadius: BorderRadius.circular(12),
    border: Border.all(color: Colors.amber.shade700),
    boxShadow: const [BoxShadow(blurRadius: 4, offset: Offset(0, 2))],
  ),
  child: const Text('Card-ish'),
)
```

Shortcut: if you only need padding, use `Padding(padding: ..., child: ...)` instead of `Container`. Same for `SizedBox(width: 16)` instead of `Container(width: 16)`.

## Stack — absolute positioning

```dart
Stack(
  children: [
    Image.network('https://...'),
    Positioned(
      bottom: 8, right: 8,
      child: Icon(Icons.favorite, color: Colors.white),
    ),
  ],
)
```

Use `Stack` when you want children to overlap (badges, image overlays). `Positioned` is the only child that gets to specify pixel offsets.

## ListView — scrollable column

```dart
ListView(
  children: const [
    ListTile(title: Text('One')),
    ListTile(title: Text('Two')),
    ListTile(title: Text('Three')),
  ],
)
```

For large/dynamic lists use `ListView.builder` — it lazy-renders only visible items (like virtualization in React):

```dart
ListView.builder(
  itemCount: items.length,
  itemBuilder: (context, i) => ListTile(title: Text(items[i])),
)
```

Don't put a `Column` inside something unbounded if you want scrolling — use `ListView` or wrap in `SingleChildScrollView`.

## Common helper widgets

| Widget                   | Use                                  |
|--------------------------|--------------------------------------|
| `SizedBox(height: 16)`   | spacer                               |
| `Padding`                | padding only                         |
| `Center`                 | center child                         |
| `Align`                  | align child to a corner/edge         |
| `AspectRatio`            | force a child to a w/h ratio         |
| `SafeArea`               | avoid notches & system bars          |
| `Wrap`                   | flex wrap (multi-line row of chips)  |
| `GridView.builder`       | grid layout                          |

## Debugging layouts

- Run the app, then in VS Code open **Flutter DevTools → Widget Inspector**. You can hover the device and see widget bounds — it's the React DevTools equivalent.
- The dreaded yellow-and-black stripes ≈ overflow error. Usually means a `Row`/`Column` child is too wide/tall. Wrap it in `Expanded` or `Flexible`, or constrain its size.

## Tiny exercise

Build this card:

```
+---------------------------+
|  [avatar]  Ali Khan       |
|            ali@email.com  |
|                           |
|  [Follow]      [Message]  |
+---------------------------+
```

Sketch:

```dart
Container(
  padding: const EdgeInsets.all(16),
  decoration: BoxDecoration(
    color: Colors.white,
    borderRadius: BorderRadius.circular(12),
    boxShadow: const [BoxShadow(blurRadius: 6, color: Colors.black12)],
  ),
  child: Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      Row(
        children: [
          const CircleAvatar(child: Text('A')),
          const SizedBox(width: 12),
          Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: const [
              Text('Ali Khan', style: TextStyle(fontWeight: FontWeight.bold)),
              Text('ali@email.com', style: TextStyle(color: Colors.grey)),
            ],
          ),
        ],
      ),
      const SizedBox(height: 16),
      Row(
        children: [
          Expanded(child: ElevatedButton(onPressed: () {}, child: const Text('Follow'))),
          const SizedBox(width: 8),
          Expanded(child: OutlinedButton(onPressed: () {}, child: const Text('Message'))),
        ],
      ),
    ],
  ),
)
```

**Next:** [04 — State](04-state.md)
