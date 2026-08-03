# Lesson 17: Implement a Queue Using Two Stacks

## Problem Statement

Implement a first-in first-out (FIFO) queue using only two stacks. The implemented queue should support the following operations:

- `enqueue(x)` -- Push element `x` to the back of the queue.
- `dequeue()` -- Remove and return the element from the front of the queue.
- `peek()` -- Return the element at the front of the queue without removing it.
- `isEmpty()` -- Return whether the queue is empty.

You must use only standard stack operations: `push to top`, `pop from top`, `peek at top`, and `is empty`.

### Examples

```
Input:
  enqueue(1)
  enqueue(2)
  peek()      -> returns 1
  dequeue()   -> returns 1
  isEmpty()   -> returns false
  dequeue()   -> returns 2
  isEmpty()   -> returns true

Input:
  enqueue(10)
  enqueue(20)
  enqueue(30)
  dequeue()   -> returns 10
  enqueue(40)
  dequeue()   -> returns 20
  dequeue()   -> returns 30
  dequeue()   -> returns 40
```

**Constraints:**
- `1 <= x <= 9`
- At most 100 calls will be made to enqueue, dequeue, peek, and isEmpty.
- All calls to dequeue and peek are valid (the queue is not empty when called).

## Step-by-Step Approach

### Approach 1: Lazy Transfer (Amortized O(1) Dequeue)

Use two stacks: `stackIn` for enqueue operations and `stackOut` for dequeue operations.

1. **Enqueue:** Always push onto `stackIn`. This is O(1).
2. **Dequeue/Peek:** Check `stackOut`:
   - If `stackOut` is not empty, pop/peek from it directly.
   - If `stackOut` is empty, transfer ALL elements from `stackIn` to `stackOut` (pop each from `stackIn` and push onto `stackOut`). This reverses the order, putting the oldest element on top. Then pop/peek from `stackOut`.
3. **isEmpty:** Both stacks must be empty.

The key insight is that transferring only when `stackOut` is empty means each element is moved at most once, giving amortized O(1) per operation.

### Approach 2: Eager Transfer (O(n) Enqueue)

1. **Enqueue:** Transfer all elements from `stackMain` to `stackTemp`, push the new element onto `stackMain`, then transfer everything back from `stackTemp` to `stackMain`. This keeps `stackMain` in queue order at all times.
2. **Dequeue/Peek:** Simply pop/peek from `stackMain`.
3. **isEmpty:** Check if `stackMain` is empty.

This approach is simpler conceptually but makes every enqueue O(n).

## Solution in JavaScript

### Approach 1: Lazy Transfer (Recommended)

```javascript
class MyQueue {
  constructor() {
    this.stackIn = [];
    this.stackOut = [];
  }

  enqueue(x) {
    this.stackIn.push(x);
  }

  dequeue() {
    this._transfer();
    return this.stackOut.pop();
  }

  peek() {
    this._transfer();
    return this.stackOut[this.stackOut.length - 1];
  }

  isEmpty() {
    return this.stackIn.length === 0 && this.stackOut.length === 0;
  }

  _transfer() {
    if (this.stackOut.length === 0) {
      while (this.stackIn.length > 0) {
        this.stackOut.push(this.stackIn.pop());
      }
    }
  }
}
```

### Approach 2: Eager Transfer

```javascript
class MyQueueEager {
  constructor() {
    this.stackMain = [];
    this.stackTemp = [];
  }

  enqueue(x) {
    // Move everything to temp
    while (this.stackMain.length > 0) {
      this.stackTemp.push(this.stackMain.pop());
    }
    // Push new element at the bottom
    this.stackMain.push(x);
    // Move everything back
    while (this.stackTemp.length > 0) {
      this.stackMain.push(this.stackTemp.pop());
    }
  }

  dequeue() {
    return this.stackMain.pop();
  }

  peek() {
    return this.stackMain[this.stackMain.length - 1];
  }

  isEmpty() {
    return this.stackMain.length === 0;
  }
}
```

## Solution in Python

### Approach 1: Lazy Transfer (Recommended)

```python
class MyQueue:
    def __init__(self):
        self.stack_in = []
        self.stack_out = []

    def enqueue(self, x: int) -> None:
        self.stack_in.append(x)

    def dequeue(self) -> int:
        self._transfer()
        return self.stack_out.pop()

    def peek(self) -> int:
        self._transfer()
        return self.stack_out[-1]

    def is_empty(self) -> bool:
        return not self.stack_in and not self.stack_out

    def _transfer(self):
        if not self.stack_out:
            while self.stack_in:
                self.stack_out.append(self.stack_in.pop())
```

### Approach 2: Eager Transfer

```python
class MyQueueEager:
    def __init__(self):
        self.stack_main = []
        self.stack_temp = []

    def enqueue(self, x: int) -> None:
        while self.stack_main:
            self.stack_temp.append(self.stack_main.pop())
        self.stack_main.append(x)
        while self.stack_temp:
            self.stack_main.append(self.stack_temp.pop())

    def dequeue(self) -> int:
        return self.stack_main.pop()

    def peek(self) -> int:
        return self.stack_main[-1]

    def is_empty(self) -> bool:
        return not self.stack_main
```

## Walkthrough Example

**Using Approach 1 (Lazy Transfer):**

```
Operation: enqueue(1)
  Push 1 onto stackIn
  stackIn:  [1]       stackOut: []

Operation: enqueue(2)
  Push 2 onto stackIn
  stackIn:  [1, 2]    stackOut: []

Operation: enqueue(3)
  Push 3 onto stackIn
  stackIn:  [1, 2, 3] stackOut: []

Operation: dequeue()
  stackOut is empty -> transfer all from stackIn to stackOut
    pop 3 from stackIn, push onto stackOut -> stackOut: [3]
    pop 2 from stackIn, push onto stackOut -> stackOut: [3, 2]
    pop 1 from stackIn, push onto stackOut -> stackOut: [3, 2, 1]
  stackIn:  []         stackOut: [3, 2, 1]
  Pop from stackOut -> returns 1
  stackIn:  []         stackOut: [3, 2]

Operation: enqueue(4)
  Push 4 onto stackIn
  stackIn:  [4]        stackOut: [3, 2]

Operation: dequeue()
  stackOut is NOT empty -> no transfer needed
  Pop from stackOut -> returns 2
  stackIn:  [4]        stackOut: [3]

Operation: dequeue()
  stackOut is NOT empty -> no transfer needed
  Pop from stackOut -> returns 3
  stackIn:  [4]        stackOut: []

Operation: dequeue()
  stackOut is empty -> transfer all from stackIn to stackOut
    pop 4 from stackIn, push onto stackOut -> stackOut: [4]
  Pop from stackOut -> returns 4
  stackIn:  []         stackOut: []

Dequeue order: 1, 2, 3, 4  (FIFO order preserved)
```

## Complexity Analysis

| Approach      | Operation | Time Complexity    | Space Complexity | Notes                                       |
|---------------|-----------|--------------------|------------------|---------------------------------------------|
| Lazy Transfer | enqueue   | O(1)               | O(n)             | Always just a push                          |
| Lazy Transfer | dequeue   | O(1) amortized     | O(n)             | Each element transferred at most once       |
| Lazy Transfer | peek      | O(1) amortized     | O(n)             | Same transfer logic as dequeue              |
| Lazy Transfer | isEmpty   | O(1)               | O(1)             | Two length checks                           |
| Eager Transfer| enqueue   | O(n)               | O(n)             | Must move all elements twice per enqueue    |
| Eager Transfer| dequeue   | O(1)               | O(n)             | Direct pop from correctly ordered stack     |
| Eager Transfer| peek      | O(1)               | O(n)             | Direct peek                                 |

## Key Takeaways

1. **Two stacks can simulate a queue** because reversing a stack flips the order. Pouring stack A into stack B reverses the LIFO order into FIFO order.
2. **The lazy transfer approach is superior.** By only transferring when `stackOut` is empty, each element is moved exactly twice in its lifetime (once into `stackIn`, once into `stackOut`), yielding amortized O(1) per operation.
3. **Amortized analysis matters in interviews.** Be prepared to explain why the amortized cost is O(1): across n operations, the total number of element moves is at most 2n.
4. **This problem tests your understanding of abstract data types.** You must simulate one ADT (queue) using another (stack) while respecting the constraint that only stack operations are allowed.
5. **Common follow-up:** "Can you implement a stack using two queues?" The same reversal principle applies in the opposite direction.
