# Lesson 13: Merge Two Sorted Linked Lists

## Problem Statement

You are given the heads of two sorted linked lists `list1` and `list2`. Merge the two lists into one sorted list. The merged list should be made by splicing together the nodes of the two input lists. Return the head of the merged linked list.

**LeetCode 21 - Easy**

### Examples

```
Example 1:
  Input:  list1 = 1 -> 2 -> 4 -> null
          list2 = 1 -> 3 -> 4 -> null
  Output: 1 -> 1 -> 2 -> 3 -> 4 -> 4 -> null

Example 2:
  Input:  list1 = null
          list2 = null
  Output: null

Example 3:
  Input:  list1 = null
          list2 = 0 -> null
  Output: 0 -> null
```

## Step-by-Step Approach

### Approach 1: Brute Force - Collect, Sort, Rebuild

1. Traverse both lists, collect all values into an array.
2. Sort the array.
3. Build a new linked list from the sorted array.

This ignores the fact that both lists are already sorted and is wasteful at O((m+n) log(m+n)).

### Approach 2: Iterative with Dummy Node (Optimal)

Use a **dummy node** as a starting anchor and a `tail` pointer to build the merged list:

1. Create a `dummy` node (any value). Set `tail = dummy`.
2. While both `list1` and `list2` are not null:
   - Compare the values at the heads of each list.
   - Attach the smaller node to `tail.next`.
   - Advance the pointer of whichever list we took the node from.
   - Advance `tail`.
3. When one list is exhausted, attach the remaining part of the other list to `tail.next`.
4. Return `dummy.next` (the real head of the merged list).

The dummy node eliminates special-casing for which list provides the first node.

### Approach 3: Recursive

1. Base case: if one list is null, return the other.
2. Compare the head values. Whichever is smaller becomes the head of the result.
3. Recursively merge the rest: the chosen head's `next` is the result of merging the remainder with the other list.

Elegant but uses O(m+n) stack space.

## Solution in JavaScript

```javascript
// Definition of a singly linked list node
class ListNode {
  constructor(val = 0, next = null) {
    this.val = val;
    this.next = next;
  }
}

// ---------- Approach 2: Iterative with Dummy Node ----------
function mergeTwoLists(list1, list2) {
  const dummy = new ListNode(-1); // placeholder head
  let tail = dummy;

  while (list1 !== null && list2 !== null) {
    if (list1.val <= list2.val) {
      tail.next = list1;
      list1 = list1.next;
    } else {
      tail.next = list2;
      list2 = list2.next;
    }
    tail = tail.next;
  }

  // Attach whichever list still has remaining nodes
  tail.next = list1 !== null ? list1 : list2;

  return dummy.next;
}

// ---------- Approach 3: Recursive ----------
function mergeTwoListsRecursive(list1, list2) {
  // Base cases
  if (list1 === null) return list2;
  if (list2 === null) return list1;

  if (list1.val <= list2.val) {
    list1.next = mergeTwoListsRecursive(list1.next, list2);
    return list1;
  } else {
    list2.next = mergeTwoListsRecursive(list1, list2.next);
    return list2;
  }
}
```

## Solution in Python

```python
# Definition of a singly linked list node
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

# ---------- Approach 2: Iterative with Dummy Node ----------
def merge_two_lists(list1: ListNode, list2: ListNode) -> ListNode:
    dummy = ListNode(-1)  # placeholder head
    tail = dummy

    while list1 is not None and list2 is not None:
        if list1.val <= list2.val:
            tail.next = list1
            list1 = list1.next
        else:
            tail.next = list2
            list2 = list2.next
        tail = tail.next

    # Attach whichever list still has remaining nodes
    tail.next = list1 if list1 is not None else list2

    return dummy.next

# ---------- Approach 3: Recursive ----------
def merge_two_lists_recursive(list1: ListNode, list2: ListNode) -> ListNode:
    # Base cases
    if list1 is None:
        return list2
    if list2 is None:
        return list1

    if list1.val <= list2.val:
        list1.next = merge_two_lists_recursive(list1.next, list2)
        return list1
    else:
        list2.next = merge_two_lists_recursive(list1, list2.next)
        return list2
```

## Walkthrough Example

**Input:**
```
list1: 1 -> 3 -> 5 -> null
list2: 2 -> 4 -> 6 -> null
```

### Iterative Trace

```
dummy = [-1] -> null
tail  = dummy

--- Iteration 1 ---
  list1.val = 1, list2.val = 2
  1 <= 2, so attach list1 node(1)
  tail.next = node(1), list1 advances to node(3)
  tail = node(1)
  Merged so far: [-1] -> 1

--- Iteration 2 ---
  list1.val = 3, list2.val = 2
  3 > 2, so attach list2 node(2)
  tail.next = node(2), list2 advances to node(4)
  tail = node(2)
  Merged so far: [-1] -> 1 -> 2

--- Iteration 3 ---
  list1.val = 3, list2.val = 4
  3 <= 4, so attach list1 node(3)
  tail.next = node(3), list1 advances to node(5)
  tail = node(3)
  Merged so far: [-1] -> 1 -> 2 -> 3

--- Iteration 4 ---
  list1.val = 5, list2.val = 4
  5 > 4, so attach list2 node(4)
  tail.next = node(4), list2 advances to node(6)
  tail = node(4)
  Merged so far: [-1] -> 1 -> 2 -> 3 -> 4

--- Iteration 5 ---
  list1.val = 5, list2.val = 6
  5 <= 6, so attach list1 node(5)
  tail.next = node(5), list1 advances to null
  tail = node(5)
  Merged so far: [-1] -> 1 -> 2 -> 3 -> 4 -> 5

--- Loop ends (list1 is null) ---
  tail.next = list2 = node(6)
  Merged: [-1] -> 1 -> 2 -> 3 -> 4 -> 5 -> 6 -> null

Return dummy.next = node(1)
Output: 1 -> 2 -> 3 -> 4 -> 5 -> 6 -> null
```

## Complexity Analysis

| Approach              | Time Complexity | Space Complexity | Notes                                      |
|-----------------------|-----------------|------------------|--------------------------------------------|
| Collect + Sort        | O((m+n) log(m+n)) | O(m+n)       | Ignores pre-sorted property                |
| Iterative (dummy)     | O(m+n)          | O(1)             | Only pointer manipulation, no new nodes    |
| Recursive             | O(m+n)          | O(m+n)           | Call stack depth equals total node count   |

Where `m` and `n` are the lengths of the two lists.

## Key Takeaways

1. **Dummy node technique**: Creating a dummy/sentinel node avoids special-case logic for initializing the head of the result list. This is one of the most useful linked list tricks.
2. **This is the merge step of merge sort**: The exact same logic is used in the merge phase of merge sort. Understanding this well prepares you for "Sort List" (LeetCode 148) and "Merge k Sorted Lists" (LeetCode 23).
3. **Use `<=` for stability**: Using `<=` (not `<`) when comparing ensures nodes from `list1` come first when values are equal, preserving relative order (stable merge).
4. **Don't forget the remainder**: After the while loop, one list may still have nodes. A single assignment `tail.next = remaining` handles it -- no need for another loop since the remaining nodes are already linked and sorted.
5. **Iterative is preferred**: O(1) space vs O(m+n) for recursion. Interviewers appreciate the iterative solution.
6. **Edge cases**: Both lists empty, one list empty, lists of different lengths, lists with duplicate values. The dummy node approach handles all of them without extra code.
