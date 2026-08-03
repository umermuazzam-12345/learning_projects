# Lesson 18: Min Stack

## Problem Statement

Design a stack that supports the following operations in O(1) time:

- `push(val)` -- Push element `val` onto the stack.
- `pop()` -- Remove the element on top of the stack.
- `top()` -- Get the top element of the stack.
- `getMin()` -- Retrieve the minimum element in the stack.

Each operation must run in **O(1) time complexity**.

### Examples

```
Input:
  push(-2)
  push(0)
  push(-3)
  getMin()   -> returns -3
  pop()
  top()      -> returns 0
  getMin()   -> returns -2

Input:
  push(5)
  push(3)
  push(7)
  push(1)
  getMin()   -> returns 1
  pop()
  getMin()   -> returns 3
  pop()
  top()      -> returns 3
  getMin()   -> returns 3
```

**Constraints:**
- `-2^31 <= val <= 2^31 - 1`
- Methods `pop`, `top`, and `getMin` will always be called on non-empty stacks.
- At most `3 * 10^4` calls will be made to push, pop, top, and getMin.

## Step-by-Step Approach

### Approach 1: Auxiliary Min Stack

1. Maintain two stacks: a `main` stack for all values and a `minStack` that tracks the current minimum.
2. **Push:** Push `val` onto `main`. If `minStack` is empty or `val <= minStack.top()`, also push `val` onto `minStack`.
3. **Pop:** Pop from `main`. If the popped value equals `minStack.top()`, also pop from `minStack`.
4. **Top:** Return `main.top()`.
5. **getMin:** Return `minStack.top()`.

The `minStack` always has the current minimum on top because we only push when a new minimum (or equal) arrives and only pop when that minimum leaves.

### Approach 2: Stack of Pairs

1. Use a single stack where each entry is a pair: `(value, current_minimum)`.
2. **Push:** Compute the new minimum as `min(val, current_min)`. Push `(val, new_min)`.
3. **Pop:** Pop the top pair.
4. **Top:** Return the value component of the top pair.
5. **getMin:** Return the minimum component of the top pair.

This is simpler but uses more space since every entry stores its own minimum snapshot.

### Approach 3: Single Stack with Encoding (Advanced)

1. Use a single stack and a variable `currentMin`.
2. **Push:** If `val >= currentMin`, push `val` normally. If `val < currentMin`, push `2 * val - currentMin` (an encoded value that is always less than `val`), then update `currentMin = val`.
3. **Pop:** If `top >= currentMin`, pop normally. If `top < currentMin`, the actual value is `currentMin`, and restore the previous min as `2 * currentMin - top`.
4. This avoids extra space but is tricky and can overflow with large integers.

## Solution in JavaScript

### Approach 1: Auxiliary Min Stack

```javascript
class MinStack {
  constructor() {
    this.stack = [];
    this.minStack = [];
  }

  push(val) {
    this.stack.push(val);
    if (
      this.minStack.length === 0 ||
      val <= this.minStack[this.minStack.length - 1]
    ) {
      this.minStack.push(val);
    }
  }

  pop() {
    const val = this.stack.pop();
    if (val === this.minStack[this.minStack.length - 1]) {
      this.minStack.pop();
    }
  }

  top() {
    return this.stack[this.stack.length - 1];
  }

  getMin() {
    return this.minStack[this.minStack.length - 1];
  }
}
```

### Approach 2: Stack of Pairs

```javascript
class MinStackPairs {
  constructor() {
    this.stack = []; // each entry: [value, currentMin]
  }

  push(val) {
    const currentMin =
      this.stack.length === 0
        ? val
        : Math.min(val, this.stack[this.stack.length - 1][1]);
    this.stack.push([val, currentMin]);
  }

  pop() {
    this.stack.pop();
  }

  top() {
    return this.stack[this.stack.length - 1][0];
  }

  getMin() {
    return this.stack[this.stack.length - 1][1];
  }
}
```

## Solution in Python

### Approach 1: Auxiliary Min Stack

```python
class MinStack:
    def __init__(self):
        self.stack = []
        self.min_stack = []

    def push(self, val: int) -> None:
        self.stack.append(val)
        if not self.min_stack or val <= self.min_stack[-1]:
            self.min_stack.append(val)

    def pop(self) -> None:
        val = self.stack.pop()
        if val == self.min_stack[-1]:
            self.min_stack.pop()

    def top(self) -> int:
        return self.stack[-1]

    def get_min(self) -> int:
        return self.min_stack[-1]
```

### Approach 2: Stack of Pairs

```python
class MinStackPairs:
    def __init__(self):
        self.stack = []  # each entry: (value, current_min)

    def push(self, val: int) -> None:
        current_min = min(val, self.stack[-1][1]) if self.stack else val
        self.stack.append((val, current_min))

    def pop(self) -> None:
        self.stack.pop()

    def top(self) -> int:
        return self.stack[-1][0]

    def get_min(self) -> int:
        return self.stack[-1][1]
```

## Walkthrough Example

**Using Approach 1 (Auxiliary Min Stack):**

```
Operation: push(5)
  stack:    [5]
  minStack: [5]       (5 <= empty, so push)

Operation: push(3)
  stack:    [5, 3]
  minStack: [5, 3]    (3 <= 5, so push)

Operation: push(7)
  stack:    [5, 3, 7]
  minStack: [5, 3]    (7 > 3, do NOT push to minStack)

Operation: push(3)
  stack:    [5, 3, 7, 3]
  minStack: [5, 3, 3]  (3 <= 3, so push -- note the <= not <)

Operation: getMin() -> returns 3  (top of minStack)

Operation: pop()
  Popped 3 from stack.  3 == minStack top (3), so pop minStack too.
  stack:    [5, 3, 7]
  minStack: [5, 3]

Operation: getMin() -> returns 3  (top of minStack, still correct)

Operation: pop()
  Popped 7 from stack.  7 != minStack top (3), so minStack unchanged.
  stack:    [5, 3]
  minStack: [5, 3]

Operation: pop()
  Popped 3 from stack.  3 == minStack top (3), so pop minStack too.
  stack:    [5]
  minStack: [5]

Operation: getMin() -> returns 5  (top of minStack)
```

**Why `<=` and not `<` when pushing to minStack:**

If we only push when strictly less than, and we have duplicate minimums, popping one copy would remove the min entry even though another copy still exists in the main stack. Using `<=` ensures we track every occurrence.

## Complexity Analysis

| Approach            | Operation | Time Complexity | Space Complexity | Notes                                          |
|---------------------|-----------|-----------------|------------------|------------------------------------------------|
| Auxiliary Min Stack  | push      | O(1)            | O(n)             | Best case minStack is much smaller than stack  |
| Auxiliary Min Stack  | pop       | O(1)            | O(n)             |                                                |
| Auxiliary Min Stack  | top       | O(1)            | O(n)             |                                                |
| Auxiliary Min Stack  | getMin    | O(1)            | O(n)             |                                                |
| Stack of Pairs       | push      | O(1)            | O(n)             | Always 2n space (every entry stores its min)   |
| Stack of Pairs       | pop       | O(1)            | O(n)             |                                                |
| Stack of Pairs       | top       | O(1)            | O(n)             |                                                |
| Stack of Pairs       | getMin    | O(1)            | O(n)             |                                                |
| Single Stack Encoded | all ops   | O(1)            | O(1) extra       | Risk of integer overflow with large values     |

## Key Takeaways

1. **Auxiliary data structures unlock O(1) queries.** The core idea is to trade space for time by maintaining extra state that answers "what is the minimum?" at every point.
2. **Use `<=` not `<` when pushing to the min stack.** This is the most common bug. Duplicate values that equal the current minimum must all be tracked.
3. **The pairs approach is safer in interviews.** It avoids the duplicate-handling bug entirely because each stack frame independently records its own minimum.
4. **This pattern generalizes.** The same technique works for tracking the maximum, the second minimum, or other aggregate values alongside a stack.
5. **Interview follow-ups:** "What if you need getMax too?" (maintain a max stack as well), "What if memory is tight?" (consider the encoding approach).
