# Lesson 12: Detect a Cycle in a Linked List

## Problem Statement

Given the head of a linked list, determine if the linked list has a cycle in it.

A cycle exists when a node's `next` pointer points back to a previously visited node, making it impossible to reach the end (`null`). Return `true` if there is a cycle, `false` otherwise.

**LeetCode 141 - Easy**

### Examples

```
Example 1:
  Input:  3 -> 2 -> 0 -> -4 --+
               ^               |
               +---------------+
  (tail connects to node at index 1)
  Output: true

Example 2:
  Input:  1 -> 2 --+
          ^        |
          +--------+
  (tail connects to node at index 0)
  Output: true

Example 3:
  Input:  1 -> null
  Output: false (no cycle)
```

## Step-by-Step Approach

### Approach 1: Hash Set (O(n) space)

1. Maintain a set of visited nodes.
2. Traverse the list. For each node, check if it is already in the set.
3. If yes, a cycle exists. If you reach `null`, there is no cycle.

This is straightforward but uses O(n) extra space.

### Approach 2: Floyd's Tortoise and Hare Algorithm (Optimal)

Use two pointers moving at different speeds:

1. `slow` moves one step at a time.
2. `fast` moves two steps at a time.
3. If there is no cycle, `fast` will reach `null`.
4. If there is a cycle, `fast` will eventually lap `slow` and they will meet inside the cycle.

**Algorithm:**
1. Initialize `slow = head`, `fast = head`.
2. While `fast` is not null and `fast.next` is not null:
   - Move `slow` one step: `slow = slow.next`.
   - Move `fast` two steps: `fast = fast.next.next`.
   - If `slow === fast`, return `true` (cycle detected).
3. If the loop exits, return `false`.

### Why Floyd's Algorithm Works

Imagine `slow` and `fast` are both inside the cycle. Since `fast` gains one step on `slow` every iteration (fast moves 2, slow moves 1, net gain = 1), the gap between them decreases by 1 each step. No matter what the initial gap is, it will eventually become 0 -- meaning they meet.

More precisely:
- Let the non-cycle portion have length `L`.
- Let the cycle have length `C`.
- When `slow` enters the cycle, `fast` is already somewhere inside it.
- The distance between them inside the cycle is at most `C - 1`.
- Since the gap shrinks by 1 each step, they meet within `C - 1` more steps.

This guarantees they always meet if a cycle exists, and `fast` hits null if no cycle exists.

## Solution in JavaScript

```javascript
// Definition of a singly linked list node
class ListNode {
  constructor(val = 0, next = null) {
    this.val = val;
    this.next = next;
  }
}

// ---------- Approach 1: Hash Set ----------
function hasCycleSet(head) {
  const visited = new Set();
  let curr = head;

  while (curr !== null) {
    if (visited.has(curr)) {
      return true; // cycle detected
    }
    visited.add(curr);
    curr = curr.next;
  }

  return false;
}

// ---------- Approach 2: Floyd's Tortoise and Hare ----------
function hasCycle(head) {
  let slow = head;
  let fast = head;

  while (fast !== null && fast.next !== null) {
    slow = slow.next;       // move 1 step
    fast = fast.next.next;  // move 2 steps

    if (slow === fast) {
      return true; // they met inside the cycle
    }
  }

  return false; // fast reached the end, no cycle
}
```

## Solution in Python

```python
# Definition of a singly linked list node
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

# ---------- Approach 1: Hash Set ----------
def has_cycle_set(head: ListNode) -> bool:
    visited = set()
    curr = head

    while curr is not None:
        if curr in visited:
            return True  # cycle detected
        visited.add(curr)
        curr = curr.next

    return False

# ---------- Approach 2: Floyd's Tortoise and Hare ----------
def has_cycle(head: ListNode) -> bool:
    slow = head
    fast = head

    while fast is not None and fast.next is not None:
        slow = slow.next       # move 1 step
        fast = fast.next.next  # move 2 steps

        if slow is fast:
            return True  # they met inside the cycle

    return False  # fast reached the end, no cycle
```

## Walkthrough Example

**Input:** `3 -> 2 -> 0 -> -4`, where `-4` points back to `2` (cycle at index 1).

```
Nodes (by index): [0:3] -> [1:2] -> [2:0] -> [3:-4] -> back to [1:2]

Initial:
  slow = node(3)   (index 0)
  fast = node(3)   (index 0)

Iteration 1:
  slow = node(2)   (index 1)
  fast = node(0)   (index 2)
  slow != fast, continue

Iteration 2:
  slow = node(0)   (index 2)
  fast = node(2)   (index 1, looped back through -4 -> 2)
  slow != fast, continue

Iteration 3:
  slow = node(-4)  (index 3)
  fast = node(-4)  (index 3, moved from 2 -> 0 -> -4)
  slow == fast  =>  return true
```

**No-cycle example:** `1 -> 2 -> 3 -> null`

```
Initial:
  slow = node(1), fast = node(1)

Iteration 1:
  slow = node(2), fast = node(3)
  slow != fast

Iteration 2:
  fast.next = null, so while condition fails
  Return false
```

## Complexity Analysis

| Approach             | Time Complexity | Space Complexity | Notes                                  |
|----------------------|-----------------|------------------|----------------------------------------|
| Hash Set             | O(n)            | O(n)             | Stores all visited nodes               |
| Floyd's (two pointer)| O(n)           | O(1)             | At most O(n + C) steps, still O(n)     |

Where `n` is the number of nodes and `C` is the cycle length.

## Key Takeaways

1. **Floyd's algorithm is O(1) space**: This is the standard answer interviewers expect. The hash set approach is valid but always mention the two-pointer optimization.
2. **Compare references, not values**: You must check if `slow` and `fast` point to the same node object, not just if they hold the same value. Two different nodes can have the same value.
3. **Check `fast` AND `fast.next`**: Since `fast` moves two steps, you must guard against both being null to avoid a null pointer error.
4. **Relative speed argument**: The reason they must meet is that fast gains exactly 1 node per iteration on slow, so the gap shrinks to 0. This reasoning also works for any speeds where one is faster than the other.
5. **Follow-up -- find the cycle start (LeetCode 142)**: After detecting the meeting point, reset one pointer to `head` and move both at speed 1. They meet at the cycle entrance. This works because of the mathematical relationship between the distances.
6. **Pattern recognition**: The slow/fast pointer technique (also called the "runner" technique) is reused in many problems: find the middle, detect cycles, find cycle start, determine if a number is "happy."
