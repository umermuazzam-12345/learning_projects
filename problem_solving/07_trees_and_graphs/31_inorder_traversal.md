# Lesson 31: Binary Tree Inorder Traversal

## Problem Statement

Given the root of a binary tree, return its **inorder traversal** — visit the left subtree, then the root node, then the right subtree.

This is one of the three fundamental depth-first traversal orders:
- **Inorder** (Left, Root, Right) — for BSTs, this produces sorted output
- **Preorder** (Root, Left, Right) — useful for copying/serializing a tree
- **Postorder** (Left, Right, Root) — useful for deleting a tree or evaluating expressions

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
Input: root = [1, null, 2, 3]

    1
     \
      2
     /
    3

Output: [1, 3, 2]
```

**Example 2:**
```
Input: root = []
Output: []
```

**Example 3:**
```
Input: root = [1]
Output: [1]
```

**Example 4:**
```
Input: root = [1, 2, 3, 4, 5]

        1
       / \
      2   3
     / \
    4   5

Output: [4, 2, 5, 1, 3]
```

---

## Step-by-Step Approach

### Approach 1: Recursive

1. Base case: if the node is `null`, return.
2. Recurse on the left child.
3. Visit (record) the current node's value.
4. Recurse on the right child.

This directly mirrors the definition of inorder: Left, Root, Right.

### Approach 2: Iterative (Using a Stack)

The recursive approach uses the call stack implicitly. We can make it explicit:

1. Initialize an empty stack and set `current = root`.
2. While `current` is not null OR the stack is not empty:
   - Push `current` onto the stack and move left (`current = current.left`) until `current` is null.
   - Pop from the stack, visit the node, then move right (`current = node.right`).
3. Return the result.

The key insight: we keep going left and pushing nodes. When we can't go left anymore, we pop (visit), then try the right subtree.

---

## Solution in JavaScript

### Recursive

```javascript
function inorderTraversal(root) {
    const result = [];

    function dfs(node) {
        if (node === null) return;
        dfs(node.left);        // Left
        result.push(node.val); // Root
        dfs(node.right);       // Right
    }

    dfs(root);
    return result;
}
```

### Iterative

```javascript
function inorderTraversal(root) {
    const result = [];
    const stack = [];
    let current = root;

    while (current !== null || stack.length > 0) {
        // Go as far left as possible
        while (current !== null) {
            stack.push(current);
            current = current.left;
        }
        // Process the node
        current = stack.pop();
        result.push(current.val);
        // Move to the right subtree
        current = current.right;
    }

    return result;
}
```

### Bonus: Preorder and Postorder (Recursive)

```javascript
function preorderTraversal(root) {
    const result = [];
    function dfs(node) {
        if (!node) return;
        result.push(node.val); // Root first
        dfs(node.left);
        dfs(node.right);
    }
    dfs(root);
    return result;
}

function postorderTraversal(root) {
    const result = [];
    function dfs(node) {
        if (!node) return;
        dfs(node.left);
        dfs(node.right);
        result.push(node.val); // Root last
    }
    dfs(root);
    return result;
}
```

---

## Solution in Python

### Recursive

```python
def inorder_traversal(root):
    result = []

    def dfs(node):
        if node is None:
            return
        dfs(node.left)           # Left
        result.append(node.val)  # Root
        dfs(node.right)          # Right

    dfs(root)
    return result
```

### Iterative

```python
def inorder_traversal(root):
    result = []
    stack = []
    current = root

    while current or stack:
        # Go as far left as possible
        while current:
            stack.append(current)
            current = current.left
        # Process the node
        current = stack.pop()
        result.append(current.val)
        # Move to the right subtree
        current = current.right

    return result
```

### Bonus: Preorder and Postorder (Recursive)

```python
def preorder_traversal(root):
    result = []
    def dfs(node):
        if not node:
            return
        result.append(node.val)  # Root first
        dfs(node.left)
        dfs(node.right)
    dfs(root)
    return result

def postorder_traversal(root):
    result = []
    def dfs(node):
        if not node:
            return
        dfs(node.left)
        dfs(node.right)
        result.append(node.val)  # Root last
    dfs(root)
    return result
```

---

## Walkthrough Example

Using the tree from Example 4:

```
        1
       / \
      2   3
     / \
    4   5
```

### Recursive Trace

```
inorder(1)
  inorder(2)
    inorder(4)
      inorder(null) -> return
      visit 4          -> result = [4]
      inorder(null) -> return
    visit 2              -> result = [4, 2]
    inorder(5)
      inorder(null) -> return
      visit 5          -> result = [4, 2, 5]
      inorder(null) -> return
  visit 1                  -> result = [4, 2, 5, 1]
  inorder(3)
    inorder(null) -> return
    visit 3              -> result = [4, 2, 5, 1, 3]
    inorder(null) -> return

Final: [4, 2, 5, 1, 3]
```

### Iterative Trace

```
current = 1, stack = []

Step 1: Push left chain: stack = [1, 2, 4], current = null
Step 2: Pop 4, visit -> result = [4], current = 4.right = null
Step 3: Pop 2, visit -> result = [4, 2], current = 2.right = 5
Step 4: Push left chain: stack = [1, 5], current = null
Step 5: Pop 5, visit -> result = [4, 2, 5], current = 5.right = null
Step 6: Pop 1, visit -> result = [4, 2, 5, 1], current = 1.right = 3
Step 7: Push left chain: stack = [3], current = null
Step 8: Pop 3, visit -> result = [4, 2, 5, 1, 3], current = 3.right = null
Step 9: Stack empty and current null -> done

Final: [4, 2, 5, 1, 3]
```

---

## Complexity Analysis

| Approach   | Time Complexity | Space Complexity | Notes                                     |
|------------|-----------------|------------------|-------------------------------------------|
| Recursive  | O(n)            | O(h)             | h = height of tree; O(n) worst case (skewed) |
| Iterative  | O(n)            | O(h)             | Explicit stack replaces call stack         |

- **n** = number of nodes in the tree
- **h** = height of the tree (log n for balanced, n for skewed)

---

## Key Takeaways

1. **Inorder traversal of a BST yields sorted output.** This is a frequently tested property.
2. **The recursive solution is intuitive** — the order of the three lines (left, visit, right) directly defines the traversal type. Swap them for preorder or postorder.
3. **The iterative approach uses a stack** and follows the pattern: push everything left, pop and visit, then go right. This pattern is important for follow-up problems like "BST iterator."
4. **All three DFS traversals visit every node exactly once**, so they are all O(n) time.
5. **Know all three traversals and when each is useful:**
   - Inorder: sorted order for BSTs
   - Preorder: serialize/copy tree structure
   - Postorder: delete tree, evaluate expression trees
