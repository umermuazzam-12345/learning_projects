# Lesson 32: Maximum Depth of Binary Tree

## Problem Statement

Given the root of a binary tree, return its **maximum depth**.

The maximum depth is the number of nodes along the longest path from the root node down to the farthest leaf node.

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
Input: root = [3, 9, 20, null, null, 15, 7]

        3
       / \
      9   20
         /  \
        15   7

Output: 3
```

**Example 2:**
```
Input: root = [1, null, 2]

    1
     \
      2

Output: 2
```

**Example 3:**
```
Input: root = []
Output: 0
```

---

## Step-by-Step Approach

### Approach 1: Recursive DFS (Bottom-Up)

This is the most natural approach using the definition of depth:

1. Base case: if the node is `null`, return 0.
2. Recursively find the max depth of the left subtree.
3. Recursively find the max depth of the right subtree.
4. Return `1 + max(leftDepth, rightDepth)`.

The "1" accounts for the current node. We take the max of the two children because we want the longest path.

### Approach 2: Iterative BFS (Level-Order)

Use breadth-first search to traverse level by level. Count the number of levels:

1. If root is null, return 0.
2. Initialize a queue with the root and set `depth = 0`.
3. While the queue is not empty:
   - Process all nodes at the current level (loop `queue.length` times).
   - For each node, add its children to the queue.
   - Increment `depth` after processing each level.
4. Return `depth`.

---

## Solution in JavaScript

### Recursive DFS

```javascript
function maxDepth(root) {
    if (root === null) return 0;

    const leftDepth = maxDepth(root.left);
    const rightDepth = maxDepth(root.right);

    return 1 + Math.max(leftDepth, rightDepth);
}
```

### Iterative BFS

```javascript
function maxDepth(root) {
    if (root === null) return 0;

    const queue = [root];
    let depth = 0;

    while (queue.length > 0) {
        const levelSize = queue.length;

        for (let i = 0; i < levelSize; i++) {
            const node = queue.shift();
            if (node.left) queue.push(node.left);
            if (node.right) queue.push(node.right);
        }

        depth++;
    }

    return depth;
}
```

---

## Solution in Python

### Recursive DFS

```python
def max_depth(root):
    if root is None:
        return 0

    left_depth = max_depth(root.left)
    right_depth = max_depth(root.right)

    return 1 + max(left_depth, right_depth)
```

### Iterative BFS

```python
from collections import deque

def max_depth(root):
    if root is None:
        return 0

    queue = deque([root])
    depth = 0

    while queue:
        level_size = len(queue)

        for _ in range(level_size):
            node = queue.popleft()
            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)

        depth += 1

    return depth
```

---

## Walkthrough Example

Using Example 1:

```
        3
       / \
      9   20
         /  \
        15   7
```

### Recursive DFS Trace

```
maxDepth(3)
  maxDepth(9)
    maxDepth(null) -> 0   (left of 9)
    maxDepth(null) -> 0   (right of 9)
    return 1 + max(0, 0) = 1
  maxDepth(20)
    maxDepth(15)
      maxDepth(null) -> 0
      maxDepth(null) -> 0
      return 1 + max(0, 0) = 1
    maxDepth(7)
      maxDepth(null) -> 0
      maxDepth(null) -> 0
      return 1 + max(0, 0) = 1
    return 1 + max(1, 1) = 2
  return 1 + max(1, 2) = 3

Answer: 3
```

### Iterative BFS Trace

```
Queue: [3], depth = 0

Level 1: Process [3]
  - 3 has children 9, 20 -> add both
  Queue after: [9, 20], depth = 1

Level 2: Process [9, 20]
  - 9 has no children
  - 20 has children 15, 7 -> add both
  Queue after: [15, 7], depth = 2

Level 3: Process [15, 7]
  - 15 has no children
  - 7 has no children
  Queue after: [], depth = 3

Queue empty -> return 3

Answer: 3
```

---

## Complexity Analysis

| Approach       | Time Complexity | Space Complexity | Notes                                       |
|----------------|-----------------|------------------|---------------------------------------------|
| Recursive DFS  | O(n)            | O(h)             | Call stack depth = tree height               |
| Iterative BFS  | O(n)            | O(w)             | Queue holds at most one level; w = max width |

- **n** = number of nodes
- **h** = height of tree (O(log n) balanced, O(n) skewed)
- **w** = maximum width of tree (up to n/2 for a complete tree's last level)

---

## Key Takeaways

1. **The recursive solution is a classic example of bottom-up DFS.** The answer at each node depends on the answers from its children. This pattern (combine results from subtrees) appears in many tree problems.
2. **The one-liner to remember:** `return 0 if not root else 1 + max(maxDepth(left), maxDepth(right))`.
3. **BFS naturally counts levels.** If a problem asks about depth or levels, BFS with level-by-level processing is often a good fit.
4. **Watch for the base case.** An empty tree has depth 0. A single node has depth 1. Getting this right avoids off-by-one errors.
5. **This problem is a building block.** Many harder problems (balanced tree check, diameter, path sum) build on the same recursive depth pattern.
