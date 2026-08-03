# Lesson 33: Validate Binary Search Tree

## Problem Statement

Given the root of a binary tree, determine if it is a **valid binary search tree (BST)**.

A valid BST is defined as:
- The left subtree of a node contains only nodes with keys **less than** the node's key.
- The right subtree of a node contains only nodes with keys **greater than** the node's key.
- Both the left and right subtrees must also be binary search trees.

### TreeNode Class

```python
# Python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right
```

```javascript
// JavaScript
class TreeNode {
    constructor(val = 0, left = null, right = null) {
        this.val = val;
        this.left = left;
        this.right = right;
    }
}
```

### Examples

**Example 1:**
```
Input: root = [2, 1, 3]

      2
     / \
    1   3

Output: true
```

**Example 2:**
```
Input: root = [5, 1, 4, null, null, 3, 6]

        5
       / \
      1   4
         / \
        3   6

Output: false
Explanation: The node 3 is in the right subtree of 5 but is less than 5.
```

**Example 3 (Common Pitfall):**
```
Input:
        5
       / \
      1   6
         / \
        4   7

Output: false
Explanation: Node 4 is less than 5 but sits in 5's right subtree.
             Simply checking that 4 < 6 (its parent) is NOT enough.
```

---

## Step-by-Step Approach

### Common Pitfall: Only Comparing Parent and Child

A naive approach checks if `left.val < node.val < right.val` for every node. This fails because a node in the right subtree must be greater than **all ancestors** it is to the right of, not just its immediate parent. Example 3 above demonstrates this.

### Approach 1: Min/Max Bounds (Recursive)

Pass down valid value bounds as you recurse:

1. Start with bounds `(min = -infinity, max = +infinity)`.
2. At each node, check: `min < node.val < max`. If not, return false.
3. Recurse left with updated upper bound: `(min, node.val)`.
4. Recurse right with updated lower bound: `(node.val, max)`.
5. If all nodes pass, return true.

The key insight: going left tightens the upper bound; going right tightens the lower bound.

### Approach 2: Inorder Traversal

A valid BST's inorder traversal produces strictly increasing values:

1. Perform an inorder traversal.
2. At each visited node, check that the value is greater than the previously visited value.
3. If any value is not strictly increasing, return false.

---

## Solution in JavaScript

### Min/Max Bounds (Recursive)

```javascript
function isValidBST(root) {
    function validate(node, min, max) {
        if (node === null) return true;

        // Current node must be within bounds
        if (node.val <= min || node.val >= max) {
            return false;
        }

        // Left child must be less than current node
        // Right child must be greater than current node
        return validate(node.left, min, node.val) &&
               validate(node.right, node.val, max);
    }

    return validate(root, -Infinity, Infinity);
}
```

### Inorder Traversal

```javascript
function isValidBST(root) {
    let prev = -Infinity;

    function inorder(node) {
        if (node === null) return true;

        // Check left subtree
        if (!inorder(node.left)) return false;

        // Check current node against previous
        if (node.val <= prev) return false;
        prev = node.val;

        // Check right subtree
        return inorder(node.right);
    }

    return inorder(root);
}
```

---

## Solution in Python

### Min/Max Bounds (Recursive)

```python
def is_valid_bst(root):
    def validate(node, min_val, max_val):
        if node is None:
            return True

        # Current node must be within bounds
        if node.val <= min_val or node.val >= max_val:
            return False

        # Left child must be less than current node
        # Right child must be greater than current node
        return (validate(node.left, min_val, node.val) and
                validate(node.right, node.val, max_val))

    return validate(root, float('-inf'), float('inf'))
```

### Inorder Traversal

```python
def is_valid_bst(root):
    prev = float('-inf')

    def inorder(node):
        nonlocal prev
        if node is None:
            return True

        # Check left subtree
        if not inorder(node.left):
            return False

        # Check current node against previous
        if node.val <= prev:
            return False
        prev = node.val

        # Check right subtree
        return inorder(node.right)

    return inorder(root)
```

---

## Walkthrough Example

Using Example 2 (invalid BST):

```
        5
       / \
      1   4
         / \
        3   6
```

### Min/Max Bounds Trace

```
validate(5, -inf, +inf)
  5 > -inf and 5 < +inf? YES

  validate(1, -inf, 5)       <- left of 5, must be < 5
    1 > -inf and 1 < 5? YES
    validate(null) -> true
    validate(null) -> true
    return true

  validate(4, 5, +inf)       <- right of 5, must be > 5
    4 > 5? NO! -> return false

return false

Answer: false (node 4 is in the right subtree of 5 but 4 < 5)
```

### Inorder Trace (for the valid tree in Example 1)

```
Tree:     2
         / \
        1   3

inorder(2)
  inorder(1)
    inorder(null) -> true
    1 > -inf? YES, prev = 1
    inorder(null) -> true
    return true
  2 > 1? YES, prev = 2
  inorder(3)
    inorder(null) -> true
    3 > 2? YES, prev = 3
    inorder(null) -> true
    return true
  return true

Inorder sequence: [1, 2, 3] -> strictly increasing -> valid BST
```

---

## Complexity Analysis

| Approach            | Time Complexity | Space Complexity | Notes                                  |
|---------------------|-----------------|------------------|----------------------------------------|
| Min/Max Bounds      | O(n)            | O(h)             | Visit every node; stack depth = height |
| Inorder Traversal   | O(n)            | O(h)             | Same traversal, different check        |

- **n** = number of nodes
- **h** = height of tree (O(log n) balanced, O(n) skewed)

---

## Key Takeaways

1. **The biggest pitfall: only checking parent vs. child.** A node must satisfy bounds from ALL ancestors, not just its parent. The min/max approach naturally propagates these constraints.
2. **The min/max bounds approach is the go-to interview answer.** It is clean, efficient, and easy to explain. Remember: going left tightens the upper bound, going right tightens the lower bound.
3. **Inorder traversal of a valid BST is strictly increasing.** This gives an elegant alternative: do inorder and check that each value exceeds the previous.
4. **Use strict inequalities.** The problem states the BST has no duplicate values. If duplicates are allowed, clarify the rules (e.g., duplicates go left or right) and adjust comparisons.
5. **Start bounds at negative/positive infinity**, not at min/max integer values, to avoid edge cases with nodes that have extreme values.
