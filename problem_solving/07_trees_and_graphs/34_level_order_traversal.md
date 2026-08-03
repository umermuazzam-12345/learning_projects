# Lesson 34: Binary Tree Level Order Traversal (BFS)

## Problem Statement

Given the root of a binary tree, return the **level order traversal** of its nodes' values — that is, values grouped by level, from left to right, level by level.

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

Output: [[3], [9, 20], [15, 7]]
```

**Example 2:**
```
Input: root = [1]
Output: [[1]]
```

**Example 3:**
```
Input: root = []
Output: []
```

**Example 4:**
```
Input: root = [1, 2, 3, 4, 5, 6, 7]

          1
        /   \
       2     3
      / \   / \
     4   5 6   7

Output: [[1], [2, 3], [4, 5, 6, 7]]
```

---

## Step-by-Step Approach

### Approach 1: BFS with Queue (Standard)

BFS (Breadth-First Search) naturally processes nodes level by level. The key technique is processing one complete level per iteration:

1. If root is null, return an empty list.
2. Initialize a queue with the root node.
3. While the queue is not empty:
   - Record the current queue size — this is the number of nodes at the current level.
   - Create an empty list for this level.
   - Loop exactly `levelSize` times:
     - Dequeue a node.
     - Add its value to the current level's list.
     - Enqueue its left and right children (if they exist).
   - Add the current level's list to the result.
4. Return the result.

**Why snapshot the queue size?** At the start of each iteration, the queue contains exactly the nodes for that level. By recording the size first, we know how many to process before moving to the next level.

### Approach 2: DFS with Level Tracking (Recursive)

You can also solve this with DFS by passing the current depth:

1. Maintain a result list of lists.
2. At each node, if the result list does not have an entry for the current depth, add a new empty list.
3. Append the node's value to `result[depth]`.
4. Recurse on left and right children with `depth + 1`.

---

## Solution in JavaScript

### BFS with Queue

```javascript
function levelOrder(root) {
    if (root === null) return [];

    const result = [];
    const queue = [root];

    while (queue.length > 0) {
        const levelSize = queue.length;
        const currentLevel = [];

        for (let i = 0; i < levelSize; i++) {
            const node = queue.shift();
            currentLevel.push(node.val);

            if (node.left) queue.push(node.left);
            if (node.right) queue.push(node.right);
        }

        result.push(currentLevel);
    }

    return result;
}
```

### DFS with Level Tracking

```javascript
function levelOrder(root) {
    const result = [];

    function dfs(node, depth) {
        if (node === null) return;

        // Create a new level list if needed
        if (result.length === depth) {
            result.push([]);
        }

        result[depth].push(node.val);
        dfs(node.left, depth + 1);
        dfs(node.right, depth + 1);
    }

    dfs(root, 0);
    return result;
}
```

---

## Solution in Python

### BFS with Queue

```python
from collections import deque

def level_order(root):
    if root is None:
        return []

    result = []
    queue = deque([root])

    while queue:
        level_size = len(queue)
        current_level = []

        for _ in range(level_size):
            node = queue.popleft()
            current_level.append(node.val)

            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)

        result.append(current_level)

    return result
```

### DFS with Level Tracking

```python
def level_order(root):
    result = []

    def dfs(node, depth):
        if node is None:
            return

        # Create a new level list if needed
        if len(result) == depth:
            result.append([])

        result[depth].append(node.val)
        dfs(node.left, depth + 1)
        dfs(node.right, depth + 1)

    dfs(root, 0)
    return result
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

### BFS Trace

```
Queue: [3], result = []

--- Level 0 ---
levelSize = 1
  Dequeue 3, currentLevel = [3]
    Enqueue 9, 20
Queue: [9, 20]
result = [[3]]

--- Level 1 ---
levelSize = 2
  Dequeue 9, currentLevel = [9]
    9 has no children
  Dequeue 20, currentLevel = [9, 20]
    Enqueue 15, 7
Queue: [15, 7]
result = [[3], [9, 20]]

--- Level 2 ---
levelSize = 2
  Dequeue 15, currentLevel = [15]
    15 has no children
  Dequeue 7, currentLevel = [15, 7]
    7 has no children
Queue: []
result = [[3], [9, 20], [15, 7]]

Queue empty -> return [[3], [9, 20], [15, 7]]
```

### DFS Trace

```
dfs(3, depth=0)
  result = [[3]]
  dfs(9, depth=1)
    result = [[3], [9]]
    dfs(null) -> return
    dfs(null) -> return
  dfs(20, depth=1)
    result = [[3], [9, 20]]
    dfs(15, depth=2)
      result = [[3], [9, 20], [15]]
      dfs(null) -> return
      dfs(null) -> return
    dfs(7, depth=2)
      result = [[3], [9, 20], [15, 7]]
      dfs(null) -> return
      dfs(null) -> return

Final: [[3], [9, 20], [15, 7]]
```

---

## Complexity Analysis

| Approach            | Time Complexity | Space Complexity | Notes                                      |
|---------------------|-----------------|------------------|--------------------------------------------|
| BFS with Queue      | O(n)            | O(w)             | w = max width of tree (up to n/2)          |
| DFS with Levels     | O(n)            | O(h)             | h = height; result storage is O(n) either way |

- **n** = number of nodes
- **w** = maximum width (number of nodes at the widest level)
- **h** = height of tree

---

## Key Takeaways

1. **BFS is the textbook approach for level order traversal.** The pattern of snapshotting the queue size to process one level at a time is a fundamental BFS technique used in many problems.
2. **The BFS template to memorize:**
   ```
   queue = [root]
   while queue:
       for i in range(len(queue)):   # process one level
           node = queue.popleft()
           # ... process node ...
           if node.left:  queue.append(node.left)
           if node.right: queue.append(node.right)
   ```
3. **Use `collections.deque` in Python** for O(1) popleft. A regular list's `pop(0)` is O(n).
4. **DFS can also solve level-order problems** by tracking depth. This is sometimes simpler to write but less intuitive to explain as "BFS."
5. **This BFS pattern is the foundation for many problems:** zigzag level order, right side view, average of levels, minimum depth, and more. Master it and the variants become easy.
