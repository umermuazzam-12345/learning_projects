# Lesson 37: Flatten a Nested Array/Object

## Problem Statement

Given a deeply nested array or object, flatten it to a single level.

**Part A -- Array Flattening:** Given an array that may contain nested arrays at arbitrary depth, return a single flat array with all elements in order.

**Part B -- Object Flattening:** Given a nested object, return a flat object where nested keys are joined with dot notation.

### Examples

**Array Flattening:**

```
Input:  [1, [2, [3, [4]], 5], 6]
Output: [1, 2, 3, 4, 5, 6]

Input:  [[1, 2], [3, [4, 5]], [[6]]]
Output: [1, 2, 3, 4, 5, 6]

Input:  [1, 2, 3]
Output: [1, 2, 3]  (already flat)
```

**Object Flattening:**

```
Input:  {
  a: 1,
  b: {
    c: 2,
    d: { e: 3 }
  },
  f: 4
}
Output: { "a": 1, "b.c": 2, "b.d.e": 3, "f": 4 }

Input:  { user: { name: { first: "John", last: "Doe" }, age: 30 } }
Output: { "user.name.first": "John", "user.name.last": "Doe", "user.age": 30 }
```

---

## Step-by-Step Approach

### Array Flattening

#### Approach 1: Recursive

1. Create a result array.
2. Iterate through each element in the input array.
3. If the element is an array, recursively flatten it and concatenate the results.
4. If the element is not an array, push it to the result.
5. Return the result.

#### Approach 2: Iterative with Stack

1. Create a stack initialized with the input array elements.
2. Pop from the stack: if the item is an array, push its elements onto the stack.
3. If not an array, add to the result.
4. Reverse the result at the end (since we process in LIFO order).

#### Approach 3: Recursive with Depth Limit

1. Same as Approach 1, but accept a `depth` parameter.
2. Only recurse into sub-arrays if `depth > 0`.
3. Decrement depth at each recursive level.

### Object Flattening

#### Approach 1: Recursive with Prefix

1. Iterate through each key-value pair.
2. Build the full key path using dot notation (prefix + current key).
3. If the value is a plain object, recurse with the updated prefix.
4. Otherwise, assign the value to the flat key in the result.

#### Approach 2: Iterative with Queue

1. Use a queue of `(prefix, object)` pairs.
2. For each pair, iterate keys. If value is an object, enqueue it. Otherwise, store in result.

---

## Solution in JavaScript

### Array Flattening -- Recursive

```javascript
function flattenArray(arr) {
  const result = [];

  for (const item of arr) {
    if (Array.isArray(item)) {
      result.push(...flattenArray(item));
    } else {
      result.push(item);
    }
  }

  return result;
}

// Concise version using reduce
function flattenArrayReduce(arr) {
  return arr.reduce(
    (acc, item) =>
      acc.concat(Array.isArray(item) ? flattenArrayReduce(item) : item),
    []
  );
}
```

### Array Flattening -- Iterative with Stack

```javascript
function flattenArrayIterative(arr) {
  const stack = [...arr];
  const result = [];

  while (stack.length > 0) {
    const item = stack.pop();

    if (Array.isArray(item)) {
      // Push elements in original order (they'll be popped in reverse)
      stack.push(...item);
    } else {
      result.push(item);
    }
  }

  return result.reverse();
}
```

### Array Flattening -- With Depth Limit

```javascript
function flattenDepth(arr, depth = Infinity) {
  if (depth <= 0) return [...arr];

  const result = [];

  for (const item of arr) {
    if (Array.isArray(item)) {
      result.push(...flattenDepth(item, depth - 1));
    } else {
      result.push(item);
    }
  }

  return result;
}

// Note: JavaScript has a built-in Array.prototype.flat(depth)
// [1, [2, [3]]].flat(Infinity) => [1, 2, 3]
```

### Object Flattening -- Recursive

```javascript
function flattenObject(obj, prefix = "", result = {}) {
  for (const [key, value] of Object.entries(obj)) {
    const newKey = prefix ? `${prefix}.${key}` : key;

    if (
      value !== null &&
      typeof value === "object" &&
      !Array.isArray(value) &&
      !(value instanceof Date)
    ) {
      flattenObject(value, newKey, result);
    } else {
      result[newKey] = value;
    }
  }

  return result;
}
```

### Object Unflattening (Bonus)

```javascript
function unflattenObject(obj) {
  const result = {};

  for (const [key, value] of Object.entries(obj)) {
    const keys = key.split(".");
    let current = result;

    for (let i = 0; i < keys.length - 1; i++) {
      if (!(keys[i] in current)) {
        current[keys[i]] = {};
      }
      current = current[keys[i]];
    }

    current[keys[keys.length - 1]] = value;
  }

  return result;
}
```

---

## Solution in Python

### Array Flattening -- Recursive

```python
def flatten_array(arr):
    result = []

    for item in arr:
        if isinstance(item, list):
            result.extend(flatten_array(item))
        else:
            result.append(item)

    return result


# Generator version (memory efficient)
def flatten_gen(arr):
    for item in arr:
        if isinstance(item, list):
            yield from flatten_gen(item)
        else:
            yield item

# Usage: list(flatten_gen([1, [2, [3, [4]]]]))  => [1, 2, 3, 4]
```

### Array Flattening -- Iterative with Stack

```python
def flatten_array_iterative(arr):
    stack = list(arr)
    result = []

    while stack:
        item = stack.pop()
        if isinstance(item, list):
            stack.extend(item)  # extend pushes in order, pop gets last
        else:
            result.append(item)

    result.reverse()
    return result
```

### Array Flattening -- With Depth Limit

```python
def flatten_depth(arr, depth=float('inf')):
    if depth <= 0:
        return list(arr)

    result = []
    for item in arr:
        if isinstance(item, list):
            result.extend(flatten_depth(item, depth - 1))
        else:
            result.append(item)

    return result
```

### Object (Dict) Flattening -- Recursive

```python
def flatten_object(obj, prefix="", result=None):
    if result is None:
        result = {}

    for key, value in obj.items():
        new_key = f"{prefix}.{key}" if prefix else key

        if isinstance(value, dict):
            flatten_object(value, new_key, result)
        else:
            result[new_key] = value

    return result
```

### Object Unflattening (Bonus)

```python
def unflatten_object(obj):
    result = {}

    for key, value in obj.items():
        keys = key.split(".")
        current = result

        for k in keys[:-1]:
            if k not in current:
                current[k] = {}
            current = current[k]

        current[keys[-1]] = value

    return result
```

---

## Walkthrough Example

### Array Flattening Trace

Input: `[1, [2, [3, [4]], 5], 6]`

**Recursive approach:**

```
flattenArray([1, [2, [3, [4]], 5], 6])
├── item = 1          -> not array -> result = [1]
├── item = [2, [3, [4]], 5]  -> is array -> recurse
│   ├── flattenArray([2, [3, [4]], 5])
│   │   ├── item = 2          -> result = [2]
│   │   ├── item = [3, [4]]   -> recurse
│   │   │   ├── flattenArray([3, [4]])
│   │   │   │   ├── item = 3      -> result = [3]
│   │   │   │   ├── item = [4]    -> recurse
│   │   │   │   │   └── flattenArray([4])
│   │   │   │   │       └── item = 4  -> result = [4]
│   │   │   │   │       └── return [4]
│   │   │   │   └── result = [3, 4]
│   │   │   └── return [3, 4]
│   │   ├── item = 5          -> result = [2, 3, 4, 5]
│   │   └── return [2, 3, 4, 5]
│   └── push all -> result = [1, 2, 3, 4, 5]
├── item = 6          -> result = [1, 2, 3, 4, 5, 6]
└── return [1, 2, 3, 4, 5, 6]
```

### Object Flattening Trace

Input:
```
{ a: 1, b: { c: 2, d: { e: 3 } }, f: 4 }
```

```
Step  key    value        prefix   newKey   Action
────  ─────  ───────────  ───────  ───────  ──────────────────────────
1     "a"    1            ""       "a"      Not object -> result["a"] = 1
2     "b"    {c:2,d:{…}}  ""       "b"      Is object -> recurse(prefix="b")
3       "c"  2            "b"      "b.c"    Not object -> result["b.c"] = 2
4       "d"  {e:3}        "b"      "b.d"    Is object -> recurse(prefix="b.d")
5         "e" 3           "b.d"    "b.d.e"  Not object -> result["b.d.e"] = 3
6     "f"    4            ""       "f"      Not object -> result["f"] = 4

Final result: { "a": 1, "b.c": 2, "b.d.e": 3, "f": 4 }
```

---

## Complexity Analysis

### Array Flattening

| Approach | Time | Space | Notes |
|---|---|---|---|
| Recursive | O(n) | O(n + d) | n = total elements, d = max depth (call stack) |
| Iterative (stack) | O(n) | O(n) | No call stack risk, uses explicit stack |
| reduce/concat | O(n^2) worst | O(n) | concat creates new arrays at each level |
| Generator (Python) | O(n) | O(d) | Lazy -- only O(d) stack frames at a time |
| Built-in `.flat()` | O(n) | O(n) | Engine-optimized, preferred in production |

### Object Flattening

| Approach | Time | Space | Notes |
|---|---|---|---|
| Recursive | O(n) | O(n + d) | n = total key-value pairs, d = nesting depth |
| Iterative (queue) | O(n) | O(n) | Avoids deep recursion |

---

## Key Takeaways

1. **Always check for the right type** before recursing. For arrays, use `Array.isArray()` in JS and `isinstance(item, list)` in Python. `typeof` returns `"object"` for both arrays and objects in JS, which is a common pitfall.

2. **Iterative stack-based solutions** avoid call stack overflow on extremely deep nesting. If depth might exceed ~10,000, prefer iterative.

3. **The generator pattern in Python** (`yield from`) is elegant and memory-efficient. It produces elements lazily without building intermediate lists.

4. **Object flattening edge cases** to discuss in interviews:
   - Arrays inside objects: should `{a: [1,2]}` become `{"a.0": 1, "a.1": 2}` or `{"a": [1,2]}`?
   - `null` values: `null` has `typeof "object"` in JS -- don't recurse into it.
   - `Date` objects: these are objects but should not be flattened.
   - Circular references: guard with a `Set` of visited objects.

5. **JavaScript has built-in `Array.prototype.flat(depth)`** since ES2019. Know it exists, but be prepared to implement it from scratch in interviews.

6. **Unflattening is the natural follow-up.** If you flatten `{ a: { b: 1 } }` to `{ "a.b": 1 }`, can you reverse it? This tests your ability to build nested structures from dot-notation paths.
