# Lesson 38: Deep Clone an Object

## Problem Statement

Create a function that produces a **complete deep copy** of a nested object. The clone must have **no shared references** with the original -- modifying the clone must never affect the original, and vice versa.

The function should correctly handle:
- Nested objects and arrays
- `Date` objects
- `RegExp` objects
- `null` and primitive values
- (Bonus) `Map`, `Set`, circular references

### Examples

```
Input:
const original = {
  name: "Alice",
  scores: [90, 85, 92],
  address: {
    city: "NYC",
    coords: { lat: 40.7, lng: -74.0 }
  },
  createdAt: new Date("2024-01-15")
};

const clone = deepClone(original);

clone.scores.push(100);
clone.address.city = "LA";

original.scores   // [90, 85, 92]       -- unaffected
original.address   // { city: "NYC", ... } -- unaffected
clone.scores      // [90, 85, 92, 100]
clone.address     // { city: "LA", ... }
```

---

## Step-by-Step Approach

### Approach 1: JSON.parse(JSON.stringify()) -- Quick and Dirty

1. Serialize the object to a JSON string.
2. Parse the JSON string back into a new object.
3. This creates a completely new object tree with no shared references.

**Limitations (critical to know for interviews):**
- Loses `Date` objects (converts to strings)
- Loses `undefined` values (keys are removed)
- Loses functions
- Loses `RegExp`, `Map`, `Set`, `Symbol` keys
- Throws on circular references
- Loses prototype chain

### Approach 2: Recursive Deep Clone

1. Base case: if the value is `null` or not an object, return it directly (primitives are copied by value).
2. Handle special types: `Date`, `RegExp`, `Map`, `Set` -- create new instances.
3. Handle arrays: create a new array and recursively clone each element.
4. Handle plain objects: create a new object and recursively clone each value.
5. (Optional) Track visited objects in a `Map` to handle circular references.

### Approach 3: structuredClone() -- Modern Built-in

1. Use the built-in `structuredClone(value)` available in modern browsers and Node.js 17+.
2. Handles most types including `Date`, `Map`, `Set`, `ArrayBuffer`, and circular references.
3. Does **not** handle functions, DOM nodes, or prototype chains.

---

## Solution in JavaScript

### Approach 1: JSON Round-Trip

```javascript
function shallowDeepClone(obj) {
  return JSON.parse(JSON.stringify(obj));
}

// Demonstration of limitations:
const original = {
  date: new Date(),       // becomes a string
  undef: undefined,       // key disappears
  fn: () => {},           // key disappears
  regex: /test/gi,        // becomes {}
};
const clone = shallowDeepClone(original);
// clone.date is a string, not a Date
// clone.undef is missing
// clone.fn is missing
// clone.regex is {}
```

### Approach 2: Recursive Deep Clone (Full)

```javascript
function deepClone(value, visited = new WeakMap()) {
  // Primitives and null: return as-is
  if (value === null || typeof value !== "object") {
    return value;
  }

  // Handle circular references
  if (visited.has(value)) {
    return visited.get(value);
  }

  // Handle Date
  if (value instanceof Date) {
    return new Date(value.getTime());
  }

  // Handle RegExp
  if (value instanceof RegExp) {
    return new RegExp(value.source, value.flags);
  }

  // Handle Map
  if (value instanceof Map) {
    const mapClone = new Map();
    visited.set(value, mapClone);
    for (const [k, v] of value) {
      mapClone.set(deepClone(k, visited), deepClone(v, visited));
    }
    return mapClone;
  }

  // Handle Set
  if (value instanceof Set) {
    const setClone = new Set();
    visited.set(value, setClone);
    for (const item of value) {
      setClone.add(deepClone(item, visited));
    }
    return setClone;
  }

  // Handle Array
  if (Array.isArray(value)) {
    const arrClone = [];
    visited.set(value, arrClone);
    for (let i = 0; i < value.length; i++) {
      arrClone[i] = deepClone(value[i], visited);
    }
    return arrClone;
  }

  // Handle plain Object
  const objClone = Object.create(Object.getPrototypeOf(value));
  visited.set(value, objClone);

  for (const key of Reflect.ownKeys(value)) {
    const descriptor = Object.getOwnPropertyDescriptor(value, key);
    if (descriptor.value !== undefined) {
      descriptor.value = deepClone(descriptor.value, visited);
    }
    Object.defineProperty(objClone, key, descriptor);
  }

  return objClone;
}
```

### Approach 3: structuredClone (Modern)

```javascript
const original = {
  name: "Alice",
  scores: [90, 85],
  meta: { created: new Date(), tags: new Set(["a", "b"]) },
};

const clone = structuredClone(original);
// clone is a fully independent deep copy
// Date and Set are properly cloned
```

### Usage and Testing

```javascript
// Test deep independence
const obj = {
  a: { b: { c: 1 } },
  arr: [1, [2, 3]],
  date: new Date("2024-06-15"),
};

const cloned = deepClone(obj);

cloned.a.b.c = 999;
cloned.arr[1].push(4);

console.log(obj.a.b.c);     // 1   (unchanged)
console.log(obj.arr[1]);    // [2, 3] (unchanged)
console.log(cloned.a.b.c);  // 999
console.log(cloned.arr[1]); // [2, 3, 4]

// Test circular reference
const circular = { name: "loop" };
circular.self = circular;
const circClone = deepClone(circular);
console.log(circClone.self === circClone);  // true (self-referencing clone)
console.log(circClone !== circular);         // true (different object)
```

---

## Solution in Python

### Approach 1: copy.deepcopy (Built-in)

```python
import copy

original = {
    "name": "Alice",
    "scores": [90, 85, 92],
    "address": {
        "city": "NYC",
        "coords": {"lat": 40.7, "lng": -74.0}
    }
}

clone = copy.deepcopy(original)

clone["scores"].append(100)
clone["address"]["city"] = "LA"

print(original["scores"])        # [90, 85, 92] -- unaffected
print(original["address"]["city"])  # NYC -- unaffected
```

### Approach 2: Manual Recursive (Interview Implementation)

```python
from datetime import datetime, date


def deep_clone(value, visited=None):
    if visited is None:
        visited = {}

    # Primitives: int, float, str, bool, None
    if value is None or isinstance(value, (int, float, str, bool)):
        return value

    # Check for circular references using id()
    obj_id = id(value)
    if obj_id in visited:
        return visited[obj_id]

    # Handle datetime
    if isinstance(value, datetime):
        return datetime.fromtimestamp(value.timestamp(), tz=value.tzinfo)

    if isinstance(value, date):
        return date(value.year, value.month, value.day)

    # Handle list
    if isinstance(value, list):
        clone = []
        visited[obj_id] = clone
        for item in value:
            clone.append(deep_clone(item, visited))
        return clone

    # Handle tuple (immutable, but may contain mutable items)
    if isinstance(value, tuple):
        clone = tuple(deep_clone(item, visited) for item in value)
        visited[obj_id] = clone
        return clone

    # Handle set
    if isinstance(value, set):
        clone = set()
        visited[obj_id] = clone
        for item in value:
            clone.add(deep_clone(item, visited))
        return clone

    # Handle dict
    if isinstance(value, dict):
        clone = {}
        visited[obj_id] = clone
        for k, v in value.items():
            clone[deep_clone(k, visited)] = deep_clone(v, visited)
        return clone

    # Fallback: try to copy
    raise TypeError(f"Cannot deep clone type: {type(value)}")


# Usage
original = {
    "users": [
        {"name": "Alice", "tags": {"admin", "user"}},
        {"name": "Bob", "tags": {"user"}},
    ],
    "meta": {"count": 2, "nested": {"deep": True}}
}

clone = deep_clone(original)
clone["users"][0]["name"] = "Charlie"
clone["meta"]["nested"]["deep"] = False

print(original["users"][0]["name"])        # Alice
print(original["meta"]["nested"]["deep"])  # True
```

### Approach 3: JSON Round-Trip (Quick and Dirty)

```python
import json

def json_clone(obj):
    return json.loads(json.dumps(obj))

# Same limitations as JavaScript version:
# - No datetime, set, tuple, custom objects
# - No circular references
```

---

## Walkthrough Example

### Recursive deepClone Trace

Input:
```javascript
const obj = {
  a: 1,
  b: [2, { c: 3 }],
  d: new Date("2024-01-01")
};
deepClone(obj);
```

```
Call Stack Trace:
─────────────────────────────────────────────────────────────────────────

deepClone({ a: 1, b: [2, {c:3}], d: Date })
  │
  ├── typeof value === "object" -> yes, proceed
  ├── visited.has(value) -> no
  ├── Not Date, RegExp, Map, Set, or Array -> plain object
  ├── Create objClone = {}
  ├── visited.set(originalObj, objClone)
  │
  ├── key = "a", value = 1
  │   └── deepClone(1)
  │       └── typeof 1 !== "object" -> return 1
  │   objClone.a = 1
  │
  ├── key = "b", value = [2, {c:3}]
  │   └── deepClone([2, {c:3}])
  │       ├── Array.isArray -> yes
  │       ├── arrClone = []
  │       ├── visited.set(originalArr, arrClone)
  │       │
  │       ├── i=0: deepClone(2)
  │       │   └── return 2
  │       │   arrClone[0] = 2
  │       │
  │       ├── i=1: deepClone({c:3})
  │       │   ├── plain object -> objClone2 = {}
  │       │   ├── key = "c": deepClone(3) -> return 3
  │       │   └── return { c: 3 }  (new object)
  │       │   arrClone[1] = { c: 3 }
  │       │
  │       └── return [2, { c: 3 }]  (new array)
  │   objClone.b = [2, { c: 3 }]
  │
  ├── key = "d", value = Date("2024-01-01")
  │   └── deepClone(Date)
  │       └── value instanceof Date -> return new Date(value.getTime())
  │   objClone.d = Date("2024-01-01")  (new Date instance)
  │
  └── return { a: 1, b: [2, {c:3}], d: Date }  (all new references)
```

### Circular Reference Trace

```javascript
const obj = { name: "A" };
obj.self = obj;
deepClone(obj);
```

```
deepClone(obj)                    visited = {}
  ├── visited.has(obj)? No
  ├── objClone = {}
  ├── visited.set(obj, objClone)  visited = { obj -> objClone }
  │
  ├── key = "name": deepClone("A") -> "A"
  │
  ├── key = "self": deepClone(obj)
  │   └── visited.has(obj)? YES -> return objClone  (same clone ref!)
  │
  └── objClone.self = objClone   (circular ref preserved in clone)
```

---

## Complexity Analysis

| Approach | Time | Space | Handles Dates | Handles Circular | Handles Functions |
|---|---|---|---|---|---|
| JSON round-trip | O(n) | O(n) | No (becomes string) | No (throws) | No (lost) |
| Recursive manual | O(n) | O(n + d) | Yes | Yes (with visited map) | No |
| structuredClone | O(n) | O(n) | Yes | Yes | No (throws) |
| Python copy.deepcopy | O(n) | O(n) | Yes | Yes | Yes (ref copy) |

Where n = total number of properties/elements, d = maximum nesting depth.

| Consideration | Detail |
|---|---|
| WeakMap for visited | Allows garbage collection of original objects if no other references exist |
| Reflect.ownKeys | Captures Symbol keys and non-enumerable properties (unlike Object.keys) |
| Object.create(proto) | Preserves the prototype chain of the original |

---

## Key Takeaways

1. **Know the JSON.parse/stringify limitations cold.** Interviewers love asking what breaks: `undefined`, functions, `Date`, `RegExp`, `Map`, `Set`, `Symbol` keys, circular references, and `Infinity`/`NaN` (become `null`).

2. **`structuredClone()` is the modern answer** for production code (Node 17+, all modern browsers). Mention it to show awareness, then implement manually to demonstrate skill.

3. **Circular reference handling is the key differentiator.** Using a `WeakMap` (JS) or dict with `id()` (Python) to track visited objects is the standard technique. Without it, recursive cloning loops forever.

4. **Shallow vs. Deep copy distinction:**
   - Shallow: `Object.assign({}, obj)` or `{...obj}` copies only the first level.
   - Deep: Recursively copies all levels. No shared references at any depth.

5. **Python's `copy.deepcopy` is robust** and handles most types out of the box, including circular references. For interviews, know it exists but be ready to implement manually.

6. **Common follow-up questions:**
   - "How do you handle class instances?" -- Use `Object.create(Object.getPrototypeOf(value))` to preserve the prototype.
   - "What about getters/setters?" -- Use `Object.getOwnPropertyDescriptor` to clone property descriptors.
   - "Performance?" -- Deep clone is inherently O(n). For immutable data, consider structural sharing (like Immer or persistent data structures) instead.
