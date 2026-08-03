# Lesson 11: Reverse a Linked List

## Problem Statement

Given the head of a singly linked list, reverse the list, and return the reversed list.

Each node contains a value and a pointer to the next node. After reversal, the last node becomes the first and all pointers are flipped.

**LeetCode 206 - Easy**

### Examples

```
Example 1:
  Input:  1 -> 2 -> 3 -> 4 -> 5 -> null
  Output: 5 -> 4 -> 3 -> 2 -> 1 -> null

Example 2:
  Input:  1 -> 2 -> null
  Output: 2 -> 1 -> null

Example 3:
  Input:  null (empty list)
  Output: null
```

## Step-by-Step Approach

### Approach 1: Brute Force - Use an Array (O(n) space)

1. Traverse the list and store all values in an array.
2. Create a new linked list by reading the array in reverse.
3. This works but wastes space and does not reverse in-place.

### Approach 2: Iterative In-Place Reversal (Optimal)

The key insight is that we can reverse pointers one by one as we traverse. We need three pointers:

1. `prev` - the node behind the current node (starts as `null`).
2. `curr` - the node we are currently processing (starts as `head`).
3. `next` - temporary storage for the next node before we overwrite the pointer.

**Algorithm:**
1. Set `prev = null`, `curr = head`.
2. While `curr` is not null:
   - Save `next = curr.next` (so we don't lose the rest of the list).
   - Reverse the pointer: `curr.next = prev`.
   - Move `prev` forward: `prev = curr`.
   - Move `curr` forward: `curr = next`.
3. When `curr` becomes null, `prev` is the new head. Return `prev`.

### Approach 3: Recursive Reversal

1. Base case: if `head` is null or `head.next` is null, return `head`.
2. Recursively reverse the rest of the list: `newHead = reverse(head.next)`.
3. After the recursive call returns, `head.next` still points to the last node of the now-reversed sublist. Set `head.next.next = head` to attach `head` to the end.
4. Set `head.next = null` to avoid a cycle.
5. Return `newHead` (the new head of the fully reversed list).

## Solution in JavaScript

```javascript
// Definition of a singly linked list node
class ListNode {
  constructor(val = 0, next = null) {
    this.val = val;
    this.next = next;
  }
}

// ---------- Approach 2: Iterative ----------
function reverseListIterative(head) {
  let prev = null;
  let curr = head;

  while (curr !== null) {
    const next = curr.next; // save next node
    curr.next = prev;       // reverse the pointer
    prev = curr;            // advance prev
    curr = next;            // advance curr
  }

  return prev; // prev is the new head
}

// ---------- Approach 3: Recursive ----------
function reverseListRecursive(head) {
  // Base case: empty list or single node
  if (head === null || head.next === null) {
    return head;
  }

  // Reverse the rest of the list
  const newHead = reverseListRecursive(head.next);

  // head.next is the tail of the reversed sublist
  head.next.next = head; // point it back to head
  head.next = null;      // head is now the tail

  return newHead;
}
```

## Solution in Python

```python
# Definition of a singly linked list node
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

# ---------- Approach 2: Iterative ----------
def reverse_list_iterative(head: ListNode) -> ListNode:
    prev = None
    curr = head

    while curr is not None:
        nxt = curr.next   # save next node
        curr.next = prev  # reverse the pointer
        prev = curr       # advance prev
        curr = nxt        # advance curr

    return prev  # prev is the new head

# ---------- Approach 3: Recursive ----------
def reverse_list_recursive(head: ListNode) -> ListNode:
    # Base case: empty list or single node
    if head is None or head.next is None:
        return head

    # Reverse the rest of the list
    new_head = reverse_list_recursive(head.next)

    # head.next is the tail of the reversed sublist
    head.next.next = head  # point it back to head
    head.next = None       # head is now the tail

    return new_head
```

## Walkthrough Example

**Input:** `1 -> 2 -> 3 -> 4 -> null`

### Iterative Trace

```
Initial state:
  prev = null
  curr = 1

Step 1: curr = node(1)
  next = node(2)
  node(1).next = null      (was node(2))
  prev = node(1)
  curr = node(2)
  List state: null <- 1    2 -> 3 -> 4 -> null

Step 2: curr = node(2)
  next = node(3)
  node(2).next = node(1)   (was node(3))
  prev = node(2)
  curr = node(3)
  List state: null <- 1 <- 2    3 -> 4 -> null

Step 3: curr = node(3)
  next = node(4)
  node(3).next = node(2)   (was node(4))
  prev = node(3)
  curr = node(4)
  List state: null <- 1 <- 2 <- 3    4 -> null

Step 4: curr = node(4)
  next = null
  node(4).next = node(3)   (was null)
  prev = node(4)
  curr = null
  List state: null <- 1 <- 2 <- 3 <- 4

Loop ends (curr is null). Return prev = node(4).
Output: 4 -> 3 -> 2 -> 1 -> null
```

### Recursive Trace

```
reverse(1->2->3->4)
  reverse(2->3->4)
    reverse(3->4)
      reverse(4)
        Base case: return node(4)              newHead = node(4)
      node(3).next.next = node(3)  =>  4 -> 3
      node(3).next = null          =>  4 -> 3 -> null
      return node(4)                           newHead = node(4)
    node(2).next.next = node(2)    =>  4 -> 3 -> 2
    node(2).next = null            =>  4 -> 3 -> 2 -> null
    return node(4)                             newHead = node(4)
  node(1).next.next = node(1)      =>  4 -> 3 -> 2 -> 1
  node(1).next = null              =>  4 -> 3 -> 2 -> 1 -> null
  return node(4)

Output: 4 -> 3 -> 2 -> 1 -> null
```

## Complexity Analysis

| Approach       | Time Complexity | Space Complexity | Notes                              |
|----------------|-----------------|------------------|------------------------------------|
| Array copy     | O(n)            | O(n)             | Extra array storage                |
| Iterative      | O(n)            | O(1)             | In-place, constant extra space     |
| Recursive      | O(n)            | O(n)             | Call stack uses O(n) space         |

Where `n` is the number of nodes in the linked list.

## Key Takeaways

1. **Three-pointer pattern**: The iterative approach with `prev`, `curr`, and `next` is a fundamental linked list pattern. Memorize it -- it appears in many linked list problems.
2. **Iterative is preferred in interviews**: It uses O(1) space compared to O(n) for recursion. Always mention this trade-off.
3. **Don't lose the chain**: The most common mistake is forgetting to save `curr.next` before overwriting it. Always store the next reference first.
4. **Recursive insight**: The trick is that `head.next` still points into the reversed sublist's tail. Use `head.next.next = head` to attach the current node at the end.
5. **Edge cases to check**: Empty list (`null`), single node, two nodes. All three should work without special handling if your loop/base-case is correct.
6. **This is a building block**: Reversing a sublist appears inside harder problems like "Reverse Nodes in k-Group" and "Palindrome Linked List."
