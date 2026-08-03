# Lesson 15: Remove Nth Node From End of List

## Problem Statement

Given the head of a linked list, remove the **nth node from the end** of the list and return its head.

**LeetCode 19 - Medium**

### Examples

```
Example 1:
  Input:  head = 1 -> 2 -> 3 -> 4 -> 5 -> null, n = 2
  Output: 1 -> 2 -> 3 -> 5 -> null
  Explanation: The 2nd node from the end is 4. Remove it.

Example 2:
  Input:  head = 1 -> null, n = 1
  Output: null
  Explanation: The only node is removed.

Example 3:
  Input:  head = 1 -> 2 -> null, n = 1
  Output: 1 -> null
  Explanation: Remove the last node.

Example 4:
  Input:  head = 1 -> 2 -> null, n = 2
  Output: 2 -> null
  Explanation: Remove the first node (head).
```

**Constraints:** `n` is always valid (1 <= n <= list length).

## Step-by-Step Approach

### Approach 1: Two-Pass (Count then Remove)

1. First pass: count the total number of nodes `L`.
2. The nth node from the end is the `(L - n)`th node from the beginning (0-indexed).
3. Second pass: traverse to node `(L - n - 1)` (the node before the target) and skip over the target.

Works but requires two passes.

### Approach 2: Two Pointers with Gap of N (Optimal, One Pass)

The key insight: if you place two pointers `n` nodes apart and move them together, when the front pointer reaches the end, the back pointer is at the right position.

**Algorithm:**
1. Create a **dummy node** that points to `head`. This handles the edge case of removing the head itself.
2. Set `first = dummy`, `second = dummy`.
3. Advance `first` by `n + 1` steps. Now there is a gap of `n + 1` between `first` and `second`.
4. Move both `first` and `second` one step at a time until `first` reaches `null`.
5. At this point, `second` is the node **before** the target node.
6. Skip the target: `second.next = second.next.next`.
7. Return `dummy.next`.

**Why `n + 1` gap?** We want `second` to stop at the node *before* the one to delete so we can rewire the pointer. If `first` is `n + 1` ahead and `first` lands on `null`, then `second` is at position `L - n - 1` (one before the target).

## Solution in JavaScript

```javascript
// Definition of a singly linked list node
class ListNode {
  constructor(val = 0, next = null) {
    this.val = val;
    this.next = next;
  }
}

// ---------- Approach 1: Two-Pass ----------
function removeNthFromEndTwoPass(head, n) {
  // First pass: count nodes
  let length = 0;
  let curr = head;
  while (curr !== null) {
    length++;
    curr = curr.next;
  }

  // Edge case: removing the head
  if (n === length) {
    return head.next;
  }

  // Second pass: find the node before the target
  curr = head;
  for (let i = 0; i < length - n - 1; i++) {
    curr = curr.next;
  }

  // Skip the target node
  curr.next = curr.next.next;
  return head;
}

// ---------- Approach 2: Two Pointers (One Pass) ----------
function removeNthFromEnd(head, n) {
  const dummy = new ListNode(0, head);
  let first = dummy;
  let second = dummy;

  // Advance first by n + 1 steps
  for (let i = 0; i <= n; i++) {
    first = first.next;
  }

  // Move both until first reaches null
  while (first !== null) {
    first = first.next;
    second = second.next;
  }

  // second is now right before the target node
  second.next = second.next.next;

  return dummy.next;
}
```

## Solution in Python

```python
# Definition of a singly linked list node
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

# ---------- Approach 1: Two-Pass ----------
def remove_nth_from_end_two_pass(head: ListNode, n: int) -> ListNode:
    # First pass: count nodes
    length = 0
    curr = head
    while curr is not None:
        length += 1
        curr = curr.next

    # Edge case: removing the head
    if n == length:
        return head.next

    # Second pass: find the node before the target
    curr = head
    for _ in range(length - n - 1):
        curr = curr.next

    # Skip the target node
    curr.next = curr.next.next
    return head

# ---------- Approach 2: Two Pointers (One Pass) ----------
def remove_nth_from_end(head: ListNode, n: int) -> ListNode:
    dummy = ListNode(0, head)
    first = dummy
    second = dummy

    # Advance first by n + 1 steps
    for _ in range(n + 1):
        first = first.next

    # Move both until first reaches null
    while first is not None:
        first = first.next
        second = second.next

    # second is now right before the target node
    second.next = second.next.next

    return dummy.next
```

## Walkthrough Example

**Input:** `1 -> 2 -> 3 -> 4 -> 5 -> null`, `n = 2`

We want to remove the 2nd node from the end, which is node(4).

### Two-Pointer Trace

```
Setup:
  dummy -> 1 -> 2 -> 3 -> 4 -> 5 -> null
  first  = dummy
  second = dummy

Step 1: Advance first by n + 1 = 3 steps
  After step 1: first = node(1)
  After step 2: first = node(2)
  After step 3: first = node(3)

  Current positions:
  dummy -> 1 -> 2 -> 3 -> 4 -> 5 -> null
  second                first

Step 2: Move both until first is null

  Move 1:
    first  = node(4)
    second = node(1)
    dummy -> 1 -> 2 -> 3 -> 4 -> 5 -> null
             second              first

  Move 2:
    first  = node(5)
    second = node(2)
    dummy -> 1 -> 2 -> 3 -> 4 -> 5 -> null
                  second              first

  Move 3:
    first  = null
    second = node(3)
    dummy -> 1 -> 2 -> 3 -> 4 -> 5 -> null
                       second              first(null)

  first is null, loop ends.

Step 3: Remove the node after second
  second.next = second.next.next
  node(3).next = node(5)   (skipping node(4))

  Result: dummy -> 1 -> 2 -> 3 -> 5 -> null

Return dummy.next = node(1)
Output: 1 -> 2 -> 3 -> 5 -> null
```

### Edge Case: Removing the Head

**Input:** `1 -> 2 -> null`, `n = 2`

```
  dummy -> 1 -> 2 -> null
  first  = dummy
  second = dummy

Advance first by 3 steps:
  first = node(1), node(2), null

Move both: first is already null, loop body never runs.
  second is still at dummy.

Remove: dummy.next = dummy.next.next = node(2)

Return dummy.next = node(2)
Output: 2 -> null
```

The dummy node makes this edge case work without any special code.

## Complexity Analysis

| Approach            | Time Complexity | Space Complexity | Notes                                 |
|---------------------|-----------------|------------------|---------------------------------------|
| Two-pass            | O(L)            | O(1)             | Two traversals of the list            |
| Two pointers        | O(L)            | O(1)             | Single traversal, constant space      |

Where `L` is the length of the linked list. Both approaches are O(L), but the two-pointer method does it in strictly one pass.

## Key Takeaways

1. **The dummy node is essential**: Without it, removing the head node requires special-case logic. The dummy node before the head unifies all cases -- it is the single most important trick here.
2. **Gap of `n + 1`, not `n`**: We need `second` to land one node *before* the target so we can update `second.next`. The `n + 1` gap ensures this.
3. **Why one pass matters**: In an interview, "can you do it in one pass?" is the expected follow-up. The two-pointer technique with a fixed gap is the standard answer.
4. **Pattern: fixed-gap two pointers**: This pattern appears in several problems:
   - Remove Nth from End (this problem)
   - Rotate List (LeetCode 61): use gap to find the new tail
   - Return Kth to Last (classic interview question)
5. **Verify your understanding**: Trace through with `n = 1` (remove last), `n = length` (remove first), and `n = length` with a single node. All should work correctly.
6. **Memory management**: In languages with manual memory management (C/C++), you should free the removed node. In JavaScript and Python, garbage collection handles this automatically.
