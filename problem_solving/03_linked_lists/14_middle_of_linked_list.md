# Lesson 14: Find the Middle of a Linked List

## Problem Statement

Given the head of a singly linked list, return the middle node of the linked list.

If there are two middle nodes (even-length list), return the **second middle** node.

**LeetCode 876 - Easy**

### Examples

```
Example 1 (odd length):
  Input:  1 -> 2 -> 3 -> 4 -> 5 -> null
  Output: node with value 3
  Explanation: The middle node is 3.

Example 2 (even length):
  Input:  1 -> 2 -> 3 -> 4 -> 5 -> 6 -> null
  Output: node with value 4
  Explanation: There are two middle nodes (3 and 4). We return the second one.

Example 3:
  Input:  1 -> null
  Output: node with value 1
  Explanation: Single node is its own middle.
```

## Step-by-Step Approach

### Approach 1: Two-Pass (Count then Traverse)

1. First pass: count the total number of nodes `n`.
2. Second pass: traverse to node at index `n / 2` (integer division).
3. Return that node.

This works but requires two passes through the list.

### Approach 2: Store in Array

1. Traverse the list and store each node in an array.
2. Return the node at index `length / 2`.

Uses O(n) extra space.

### Approach 3: Slow and Fast Pointers (Optimal)

The idea is simple and elegant:

1. `slow` moves one step at a time.
2. `fast` moves two steps at a time.
3. When `fast` reaches the end, `slow` is at the middle.

**Why this works:** `fast` covers distance at twice the rate of `slow`. So when `fast` has covered the full length, `slow` has covered exactly half.

**Algorithm:**
1. Set `slow = head`, `fast = head`.
2. While `fast` is not null and `fast.next` is not null:
   - `slow = slow.next`
   - `fast = fast.next.next`
3. Return `slow`.

For even-length lists, the loop condition `fast !== null && fast.next !== null` naturally causes `slow` to land on the second middle node.

If you need the **first** middle node for even-length lists, change the condition to `fast.next !== null && fast.next.next !== null`.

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
function middleNodeTwoPass(head) {
  // First pass: count nodes
  let count = 0;
  let curr = head;
  while (curr !== null) {
    count++;
    curr = curr.next;
  }

  // Second pass: go to middle
  curr = head;
  for (let i = 0; i < Math.floor(count / 2); i++) {
    curr = curr.next;
  }

  return curr;
}

// ---------- Approach 3: Slow and Fast Pointers ----------
function middleNode(head) {
  let slow = head;
  let fast = head;

  while (fast !== null && fast.next !== null) {
    slow = slow.next;
    fast = fast.next.next;
  }

  return slow;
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
def middle_node_two_pass(head: ListNode) -> ListNode:
    # First pass: count nodes
    count = 0
    curr = head
    while curr is not None:
        count += 1
        curr = curr.next

    # Second pass: go to middle
    curr = head
    for _ in range(count // 2):
        curr = curr.next

    return curr

# ---------- Approach 3: Slow and Fast Pointers ----------
def middle_node(head: ListNode) -> ListNode:
    slow = head
    fast = head

    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next

    return slow
```

## Walkthrough Example

### Odd-length list: `1 -> 2 -> 3 -> 4 -> 5 -> null`

```
Initial:
  slow = node(1)
  fast = node(1)

Iteration 1:
  slow = node(2)
  fast = node(3)

Iteration 2:
  slow = node(3)
  fast = node(5)

Check: fast(5) is not null, but fast.next IS null
  => while condition fails, loop ends

Return slow = node(3)  [correct middle]
```

### Even-length list: `1 -> 2 -> 3 -> 4 -> 5 -> 6 -> null`

```
Initial:
  slow = node(1)
  fast = node(1)

Iteration 1:
  slow = node(2)
  fast = node(3)

Iteration 2:
  slow = node(3)
  fast = node(5)

Iteration 3:
  slow = node(4)
  fast = fast.next.next = null (moved past node(6))

Check: fast is null
  => while condition fails, loop ends

Return slow = node(4)  [second middle, as required]
```

### Visual summary of pointer positions at each step (even list):

```
Step 0:  [1]  2   3   4   5   6
          S
          F

Step 1:   1  [2]  3   4   5   6
               S
                   F

Step 2:   1   2  [3]  4   5   6
                   S
                           F

Step 3:   1   2   3  [4]  5   6
                       S
                                  F(null)

slow is at 4 => return node(4)
```

## Complexity Analysis

| Approach             | Time Complexity | Space Complexity | Notes                              |
|----------------------|-----------------|------------------|------------------------------------|
| Two-pass count       | O(n)            | O(1)             | Two traversals of the list         |
| Array storage        | O(n)            | O(n)             | Stores all nodes                   |
| Slow/fast pointers   | O(n)            | O(1)             | Single pass, constant space        |

Where `n` is the number of nodes in the linked list. All approaches are O(n) time, but slow/fast does it in a single pass with O(1) space.

## Key Takeaways

1. **Slow/fast pointer is the standard technique**: When `fast` moves at 2x speed, `slow` always ends up at the midpoint. This is worth memorizing as a pattern.
2. **Loop condition controls which middle**: `while (fast && fast.next)` gives the second middle for even lists. `while (fast.next && fast.next.next)` gives the first middle. Know both variants.
3. **Single pass advantage**: In a streaming or one-pass scenario (like reading from a network), the two-pass approach is not possible. Slow/fast pointers solve this.
4. **Building block for harder problems**:
   - **Palindrome Linked List**: Find the middle, reverse the second half, compare.
   - **Sort List (Merge Sort)**: Find the middle to split the list in half.
   - **Reorder List**: Find the middle, reverse second half, interleave.
5. **Edge cases**: Single node (returns itself), two nodes (returns second), empty list (guard against null input if needed).
6. **No arithmetic needed**: Unlike the two-pass approach, you never compute `count / 2`. The pointers naturally find the middle through their speed difference.
