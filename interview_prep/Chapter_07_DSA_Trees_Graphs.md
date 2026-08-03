# Chapter 7: Trees and Graphs

---

## Part 1: Binary Trees

### Tree Node Definition

```javascript
class TreeNode {
  constructor(val, left = null, right = null) {
    this.val = val;
    this.left = left;
    this.right = right;
  }
}
```

---

### Tree Traversals

#### Inorder Traversal (Left, Root, Right)

```javascript
// Recursive
function inorderRecursive(root) {
  const result = [];
  function dfs(node) {
    if (!node) return;
    dfs(node.left);
    result.push(node.val);
    dfs(node.right);
  }
  dfs(root);
  return result;
}

// Iterative - uses a stack; push all left children, then process and go right
function inorderIterative(root) {
  const result = [];
  const stack = [];
  let current = root;

  while (current || stack.length > 0) {
    // Go as far left as possible
    while (current) {
      stack.push(current);
      current = current.left;
    }
    // Process the node
    current = stack.pop();
    result.push(current.val);
    // Move to right subtree
    current = current.right;
  }

  return result;
}
```

#### Preorder Traversal (Root, Left, Right)

```javascript
// Recursive
function preorderRecursive(root) {
  const result = [];
  function dfs(node) {
    if (!node) return;
    result.push(node.val);
    dfs(node.left);
    dfs(node.right);
  }
  dfs(root);
  return result;
}

// Iterative - push right child first so left is processed first
function preorderIterative(root) {
  if (!root) return [];
  const result = [];
  const stack = [root];

  while (stack.length > 0) {
    const node = stack.pop();
    result.push(node.val);
    if (node.right) stack.push(node.right); // right first
    if (node.left) stack.push(node.left);   // left second (processed first)
  }

  return result;
}
```

#### Postorder Traversal (Left, Right, Root)

```javascript
// Recursive
function postorderRecursive(root) {
  const result = [];
  function dfs(node) {
    if (!node) return;
    dfs(node.left);
    dfs(node.right);
    result.push(node.val);
  }
  dfs(root);
  return result;
}

// Iterative - modified preorder (Root, Right, Left) then reverse
function postorderIterative(root) {
  if (!root) return [];
  const result = [];
  const stack = [root];

  while (stack.length > 0) {
    const node = stack.pop();
    result.push(node.val);
    if (node.left) stack.push(node.left);   // left first
    if (node.right) stack.push(node.right); // right second (processed first)
  }

  return result.reverse(); // reverse gives Left, Right, Root
}
```

#### Level-Order Traversal (BFS)

```javascript
function levelOrder(root) {
  if (!root) return [];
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

---

### BST Operations

```javascript
class BST {
  constructor() {
    this.root = null;
  }

  // Insert a value - O(h) time, O(h) space for recursion
  insert(val) {
    this.root = this._insertNode(this.root, val);
  }

  _insertNode(node, val) {
    if (!node) return new TreeNode(val);
    if (val < node.val) {
      node.left = this._insertNode(node.left, val);
    } else if (val > node.val) {
      node.right = this._insertNode(node.right, val);
    }
    return node;
  }

  // Search for a value - O(h) time
  search(val) {
    let current = this.root;
    while (current) {
      if (val === current.val) return current;
      if (val < current.val) current = current.left;
      else current = current.right;
    }
    return null;
  }

  // Delete a value - O(h) time
  delete(val) {
    this.root = this._deleteNode(this.root, val);
  }

  _deleteNode(node, val) {
    if (!node) return null;

    if (val < node.val) {
      node.left = this._deleteNode(node.left, val);
    } else if (val > node.val) {
      node.right = this._deleteNode(node.right, val);
    } else {
      // Node found - three cases:
      // Case 1: Leaf node
      if (!node.left && !node.right) return null;
      // Case 2: One child
      if (!node.left) return node.right;
      if (!node.right) return node.left;
      // Case 3: Two children - replace with inorder successor
      let successor = node.right;
      while (successor.left) successor = successor.left;
      node.val = successor.val;
      node.right = this._deleteNode(node.right, successor.val);
    }

    return node;
  }

  // Find min - O(h) time
  findMin() {
    let current = this.root;
    while (current && current.left) current = current.left;
    return current ? current.val : null;
  }

  // Find max - O(h) time
  findMax() {
    let current = this.root;
    while (current && current.right) current = current.right;
    return current ? current.val : null;
  }
}
```

> **Note:** For a balanced BST, h = O(log n). For a skewed BST, h = O(n).

---

### Binary Tree Problems

---

#### Problem 1: Maximum Depth of Binary Tree

**Problem:** Given the root of a binary tree, return its maximum depth (the number of nodes along the longest path from root to the farthest leaf).

**Approach:** Recursively compute the depth of left and right subtrees and return the larger one plus 1. Base case: null node has depth 0.

```javascript
function maxDepth(root) {
  if (!root) return 0;
  return 1 + Math.max(maxDepth(root.left), maxDepth(root.right));
}
```

**Iterative BFS approach:**

```javascript
function maxDepthBFS(root) {
  if (!root) return 0;
  let depth = 0;
  const queue = [root];

  while (queue.length > 0) {
    const size = queue.length;
    depth++;
    for (let i = 0; i < size; i++) {
      const node = queue.shift();
      if (node.left) queue.push(node.left);
      if (node.right) queue.push(node.right);
    }
  }

  return depth;
}
```

**Time Complexity:** O(n) - visit every node
**Space Complexity:** O(h) recursive / O(n) BFS

---

#### Problem 2: Invert Binary Tree

**Problem:** Given the root of a binary tree, invert the tree (mirror it) and return its root.

**Approach:** For each node, swap its left and right children, then recursively invert the subtrees.

```javascript
function invertTree(root) {
  if (!root) return null;

  // Swap left and right children
  [root.left, root.right] = [root.right, root.left];

  // Recursively invert subtrees
  invertTree(root.left);
  invertTree(root.right);

  return root;
}
```

**Iterative approach:**

```javascript
function invertTreeIterative(root) {
  if (!root) return null;
  const queue = [root];

  while (queue.length > 0) {
    const node = queue.shift();
    [node.left, node.right] = [node.right, node.left];
    if (node.left) queue.push(node.left);
    if (node.right) queue.push(node.right);
  }

  return root;
}
```

**Time Complexity:** O(n)
**Space Complexity:** O(h) recursive / O(n) iterative

---

#### Problem 3: Level Order Traversal

**Problem:** Given the root of a binary tree, return the level order traversal of its nodes' values (i.e., from left to right, level by level).

**Approach:** Use BFS with a queue. Process all nodes at the current level before moving to the next.

```javascript
function levelOrder(root) {
  if (!root) return [];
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

**DFS approach (using depth tracking):**

```javascript
function levelOrderDFS(root) {
  const result = [];

  function dfs(node, depth) {
    if (!node) return;
    // Create new level array if needed
    if (result.length === depth) result.push([]);
    result[depth].push(node.val);
    dfs(node.left, depth + 1);
    dfs(node.right, depth + 1);
  }

  dfs(root, 0);
  return result;
}
```

**Time Complexity:** O(n)
**Space Complexity:** O(n)

---

#### Problem 4: Validate BST

**Problem:** Given the root of a binary tree, determine if it is a valid binary search tree.

**Approach:** Use recursion with min/max bounds. Each node must be within a valid range. Left children update the upper bound; right children update the lower bound.

```javascript
function isValidBST(root) {
  function validate(node, min, max) {
    if (!node) return true;
    // Current value must be strictly within (min, max)
    if (node.val <= min || node.val >= max) return false;
    // Left subtree values must be < node.val
    // Right subtree values must be > node.val
    return validate(node.left, min, node.val) &&
           validate(node.right, node.val, max);
  }

  return validate(root, -Infinity, Infinity);
}
```

**Inorder traversal approach (values must be strictly increasing):**

```javascript
function isValidBSTInorder(root) {
  let prev = -Infinity;
  const stack = [];
  let current = root;

  while (current || stack.length > 0) {
    while (current) {
      stack.push(current);
      current = current.left;
    }
    current = stack.pop();
    if (current.val <= prev) return false;
    prev = current.val;
    current = current.right;
  }

  return true;
}
```

**Time Complexity:** O(n)
**Space Complexity:** O(h)

---

#### Problem 5: Lowest Common Ancestor of a Binary Tree

**Problem:** Given a binary tree and two nodes p and q, find their lowest common ancestor (LCA).

**Approach:** Recursively search left and right subtrees. If both sides return a non-null result, the current node is the LCA. If only one side returns non-null, propagate that result up.

```javascript
function lowestCommonAncestor(root, p, q) {
  // Base case: reached null or found one of the target nodes
  if (!root || root === p || root === q) return root;

  // Search in left and right subtrees
  const left = lowestCommonAncestor(root.left, p, q);
  const right = lowestCommonAncestor(root.right, p, q);

  // If both sides found a target, current node is LCA
  if (left && right) return root;

  // Otherwise, return whichever side found something
  return left || right;
}
```

**For BST (optimized - exploit ordering):**

```javascript
function lcaBST(root, p, q) {
  while (root) {
    if (p.val < root.val && q.val < root.val) {
      root = root.left;   // Both in left subtree
    } else if (p.val > root.val && q.val > root.val) {
      root = root.right;  // Both in right subtree
    } else {
      return root;         // Split point = LCA
    }
  }
  return null;
}
```

**Time Complexity:** O(n) for binary tree, O(h) for BST
**Space Complexity:** O(h)

---

#### Problem 6: Diameter of Binary Tree

**Problem:** Given the root of a binary tree, return the length of the diameter (the longest path between any two nodes, measured in number of edges).

**Approach:** At each node the longest path going through it equals leftHeight + rightHeight. Track the global maximum while computing heights.

```javascript
function diameterOfBinaryTree(root) {
  let diameter = 0;

  function height(node) {
    if (!node) return 0;

    const leftH = height(node.left);
    const rightH = height(node.right);

    // Update diameter: path through this node = leftH + rightH
    diameter = Math.max(diameter, leftH + rightH);

    // Return height of this subtree
    return 1 + Math.max(leftH, rightH);
  }

  height(root);
  return diameter;
}
```

**Time Complexity:** O(n)
**Space Complexity:** O(h)

---

#### Problem 7: Balanced Binary Tree

**Problem:** Given a binary tree, determine if it is height-balanced (the depth of the two subtrees of every node never differs by more than one).

**Approach:** Use a bottom-up approach. Return -1 as a sentinel if any subtree is unbalanced. This avoids redundant height computations.

```javascript
function isBalanced(root) {
  function checkHeight(node) {
    if (!node) return 0;

    const left = checkHeight(node.left);
    if (left === -1) return -1; // Left subtree unbalanced

    const right = checkHeight(node.right);
    if (right === -1) return -1; // Right subtree unbalanced

    // If difference > 1, mark as unbalanced
    if (Math.abs(left - right) > 1) return -1;

    return 1 + Math.max(left, right);
  }

  return checkHeight(root) !== -1;
}
```

**Time Complexity:** O(n)
**Space Complexity:** O(h)

---

#### Problem 8: Serialize and Deserialize Binary Tree

**Problem:** Design an algorithm to serialize a binary tree to a string and deserialize that string back to the original tree.

**Approach:** Use preorder traversal. Represent null nodes with a marker (e.g., "N"). Use a delimiter between values.

```javascript
function serialize(root) {
  const result = [];

  function preorder(node) {
    if (!node) {
      result.push("N");
      return;
    }
    result.push(String(node.val));
    preorder(node.left);
    preorder(node.right);
  }

  preorder(root);
  return result.join(",");
}

function deserialize(data) {
  const values = data.split(",");
  let index = 0;

  function build() {
    if (index >= values.length || values[index] === "N") {
      index++;
      return null;
    }

    const node = new TreeNode(parseInt(values[index]));
    index++;
    node.left = build();
    node.right = build();
    return node;
  }

  return build();
}
```

**Time Complexity:** O(n) for both
**Space Complexity:** O(n)

---

#### Problem 9: Path Sum I and II

**Problem I:** Given a binary tree and a target sum, determine if the tree has a root-to-leaf path such that adding up all the values equals the target.

```javascript
function hasPathSum(root, targetSum) {
  if (!root) return false;

  // Check if we are at a leaf and the remaining sum equals node val
  if (!root.left && !root.right) return root.val === targetSum;

  // Recurse with reduced target
  return hasPathSum(root.left, targetSum - root.val) ||
         hasPathSum(root.right, targetSum - root.val);
}
```

**Problem II:** Find all root-to-leaf paths where each path's sum equals the target.

```javascript
function pathSum(root, targetSum) {
  const result = [];

  function dfs(node, remaining, path) {
    if (!node) return;

    path.push(node.val);

    // Leaf node check
    if (!node.left && !node.right && remaining === node.val) {
      result.push([...path]); // Copy the current path
    }

    dfs(node.left, remaining - node.val, path);
    dfs(node.right, remaining - node.val, path);

    path.pop(); // Backtrack
  }

  dfs(root, targetSum, []);
  return result;
}
```

**Time Complexity:** O(n) for Path Sum I, O(n^2) worst case for Path Sum II (copying paths)
**Space Complexity:** O(h) for I, O(n * h) for II

---

#### Problem 10: Binary Tree Right Side View

**Problem:** Given the root of a binary tree, imagine yourself standing on the right side of it. Return the values of the nodes you can see ordered from top to bottom.

**Approach:** BFS level by level. The last node processed in each level is visible from the right side.

```javascript
function rightSideView(root) {
  if (!root) return [];
  const result = [];
  const queue = [root];

  while (queue.length > 0) {
    const levelSize = queue.length;
    for (let i = 0; i < levelSize; i++) {
      const node = queue.shift();
      // Last node at this level is the right side view
      if (i === levelSize - 1) result.push(node.val);
      if (node.left) queue.push(node.left);
      if (node.right) queue.push(node.right);
    }
  }

  return result;
}
```

**DFS approach (visit right subtree first):**

```javascript
function rightSideViewDFS(root) {
  const result = [];

  function dfs(node, depth) {
    if (!node) return;
    // First node we visit at this depth is the rightmost
    if (depth === result.length) result.push(node.val);
    dfs(node.right, depth + 1); // Visit right first
    dfs(node.left, depth + 1);
  }

  dfs(root, 0);
  return result;
}
```

**Time Complexity:** O(n)
**Space Complexity:** O(n) BFS / O(h) DFS

---

#### Problem 11: Construct Binary Tree from Preorder and Inorder Traversal

**Problem:** Given two integer arrays preorder and inorder, construct and return the binary tree.

**Approach:** The first element of preorder is always the root. Find that root's position in inorder to determine left and right subtree boundaries. Use a hash map for O(1) index lookup.

```javascript
function buildTree(preorder, inorder) {
  // Map each value to its index in inorder for O(1) lookup
  const inorderMap = new Map();
  inorder.forEach((val, idx) => inorderMap.set(val, idx));

  let preIdx = 0;

  function build(inLeft, inRight) {
    if (inLeft > inRight) return null;

    // Pick the next preorder element as root
    const rootVal = preorder[preIdx];
    preIdx++;
    const root = new TreeNode(rootVal);

    // Find the root's position in inorder
    const inIdx = inorderMap.get(rootVal);

    // Build left subtree from elements before root in inorder
    root.left = build(inLeft, inIdx - 1);
    // Build right subtree from elements after root in inorder
    root.right = build(inIdx + 1, inRight);

    return root;
  }

  return build(0, inorder.length - 1);
}
```

**Time Complexity:** O(n)
**Space Complexity:** O(n) for the hash map

---

#### Problem 12: Kth Smallest Element in a BST

**Problem:** Given the root of a BST and an integer k, return the kth smallest value in the tree.

**Approach:** Inorder traversal of a BST yields values in sorted order. Perform an iterative inorder and return the kth element.

```javascript
function kthSmallest(root, k) {
  const stack = [];
  let current = root;
  let count = 0;

  while (current || stack.length > 0) {
    // Go as far left as possible
    while (current) {
      stack.push(current);
      current = current.left;
    }

    current = stack.pop();
    count++;

    // If this is the kth node, return its value
    if (count === k) return current.val;

    current = current.right;
  }

  return -1; // k is out of range
}
```

**Time Complexity:** O(h + k) where h is tree height
**Space Complexity:** O(h)

---

#### Problem 13: Binary Tree Maximum Path Sum

**Problem:** Given the root of a binary tree, find the maximum path sum. A path is any sequence of nodes connected by edges where each node appears at most once. The path does not need to pass through the root.

**Approach:** At each node, compute the maximum "gain" from its left and right subtrees (clamped to 0 to ignore negative paths). Update the global max with the path through this node: left + node + right. Return the single-direction max for the parent to use.

```javascript
function maxPathSum(root) {
  let maxSum = -Infinity;

  function maxGain(node) {
    if (!node) return 0;

    // Max gain from left and right, ignoring negative paths
    const leftGain = Math.max(0, maxGain(node.left));
    const rightGain = Math.max(0, maxGain(node.right));

    // Path through this node: left -> node -> right
    const pathSum = node.val + leftGain + rightGain;
    maxSum = Math.max(maxSum, pathSum);

    // Return the max single-direction path for the parent
    return node.val + Math.max(leftGain, rightGain);
  }

  maxGain(root);
  return maxSum;
}
```

**Time Complexity:** O(n)
**Space Complexity:** O(h)

---

#### Problem 14: Symmetric Tree

**Problem:** Given the root of a binary tree, check whether it is a mirror of itself (i.e., symmetric around its center).

**Approach:** Two trees are mirrors if their roots are equal and each tree's left subtree is a mirror of the other's right subtree.

```javascript
function isSymmetric(root) {
  if (!root) return true;

  function isMirror(t1, t2) {
    if (!t1 && !t2) return true;
    if (!t1 || !t2) return false;
    return t1.val === t2.val &&
           isMirror(t1.left, t2.right) &&
           isMirror(t1.right, t2.left);
  }

  return isMirror(root.left, root.right);
}
```

**Iterative approach:**

```javascript
function isSymmetricIterative(root) {
  if (!root) return true;
  const queue = [root.left, root.right];

  while (queue.length > 0) {
    const t1 = queue.shift();
    const t2 = queue.shift();

    if (!t1 && !t2) continue;
    if (!t1 || !t2 || t1.val !== t2.val) return false;

    // Enqueue in mirror order
    queue.push(t1.left, t2.right);
    queue.push(t1.right, t2.left);
  }

  return true;
}
```

**Time Complexity:** O(n)
**Space Complexity:** O(h) recursive / O(n) iterative

---

#### Problem 15: Flatten Binary Tree to Linked List

**Problem:** Given the root of a binary tree, flatten the tree into a "linked list" in-place using the right pointers (following preorder traversal order).

**Approach:** Process the tree in reverse preorder (right, left, root). Maintain a reference to the previously processed node and set each node's right pointer to it.

```javascript
function flatten(root) {
  let prev = null;

  function dfs(node) {
    if (!node) return;

    // Process right first, then left (reverse preorder)
    dfs(node.right);
    dfs(node.left);

    // Set right to previously processed node, left to null
    node.right = prev;
    node.left = null;
    prev = node;
  }

  dfs(root);
}
```

**Iterative approach using Morris-like method:**

```javascript
function flattenIterative(root) {
  let current = root;

  while (current) {
    if (current.left) {
      // Find the rightmost node of left subtree
      let rightmost = current.left;
      while (rightmost.right) {
        rightmost = rightmost.right;
      }

      // Connect it to current's right subtree
      rightmost.right = current.right;
      // Move left subtree to right
      current.right = current.left;
      current.left = null;
    }
    current = current.right;
  }
}
```

**Time Complexity:** O(n)
**Space Complexity:** O(h) recursive / O(1) iterative

---

## Part 2: Graphs

### Graph Representations

#### Adjacency List

The most common representation. Each vertex stores a list of its neighbors. Efficient for sparse graphs.

```javascript
// Using a Map for flexible vertex types
class GraphAdjList {
  constructor() {
    this.adjacencyList = new Map();
  }

  addVertex(vertex) {
    if (!this.adjacencyList.has(vertex)) {
      this.adjacencyList.set(vertex, []);
    }
  }

  addEdge(v1, v2, directed = false) {
    this.addVertex(v1);
    this.addVertex(v2);
    this.adjacencyList.get(v1).push(v2);
    if (!directed) {
      this.adjacencyList.get(v2).push(v1);
    }
  }

  getNeighbors(vertex) {
    return this.adjacencyList.get(vertex) || [];
  }
}
```

**Simpler representation with a plain object:**

```javascript
// Build from edge list
function buildAdjList(n, edges, directed = false) {
  const graph = Array.from({ length: n }, () => []);
  for (const [u, v] of edges) {
    graph[u].push(v);
    if (!directed) graph[v].push(u);
  }
  return graph;
}
```

#### Adjacency Matrix

Best for dense graphs or when edge lookup by vertex pair must be O(1).

```javascript
function buildAdjMatrix(n, edges, directed = false) {
  const matrix = Array.from({ length: n }, () => Array(n).fill(0));
  for (const [u, v, weight = 1] of edges) {
    matrix[u][v] = weight;
    if (!directed) matrix[v][u] = weight;
  }
  return matrix;
}
```

| Feature | Adjacency List | Adjacency Matrix |
|---|---|---|
| Space | O(V + E) | O(V^2) |
| Check if edge exists | O(degree) | O(1) |
| Get all neighbors | O(degree) | O(V) |
| Add edge | O(1) | O(1) |
| Best for | Sparse graphs | Dense graphs |

---

### BFS and DFS on Graphs

#### Breadth-First Search (BFS)

```javascript
function bfs(graph, start) {
  const visited = new Set([start]);
  const queue = [start];
  const order = [];

  while (queue.length > 0) {
    const node = queue.shift();
    order.push(node);

    for (const neighbor of graph[node]) {
      if (!visited.has(neighbor)) {
        visited.add(neighbor);
        queue.push(neighbor);
      }
    }
  }

  return order;
}
```

#### Depth-First Search (DFS)

```javascript
// Iterative DFS
function dfsIterative(graph, start) {
  const visited = new Set();
  const stack = [start];
  const order = [];

  while (stack.length > 0) {
    const node = stack.pop();
    if (visited.has(node)) continue;
    visited.add(node);
    order.push(node);

    for (const neighbor of graph[node]) {
      if (!visited.has(neighbor)) {
        stack.push(neighbor);
      }
    }
  }

  return order;
}

// Recursive DFS
function dfsRecursive(graph, start, visited = new Set()) {
  visited.add(start);
  const order = [start];

  for (const neighbor of graph[start]) {
    if (!visited.has(neighbor)) {
      order.push(...dfsRecursive(graph, neighbor, visited));
    }
  }

  return order;
}
```

---

### Topological Sort

Orders vertices of a directed acyclic graph (DAG) such that for every edge u -> v, u comes before v.

#### Kahn's Algorithm (BFS-based)

```javascript
function topologicalSortKahn(n, edges) {
  const graph = Array.from({ length: n }, () => []);
  const inDegree = Array(n).fill(0);

  for (const [u, v] of edges) {
    graph[u].push(v);
    inDegree[v]++;
  }

  // Start with all nodes that have no incoming edges
  const queue = [];
  for (let i = 0; i < n; i++) {
    if (inDegree[i] === 0) queue.push(i);
  }

  const order = [];
  while (queue.length > 0) {
    const node = queue.shift();
    order.push(node);

    for (const neighbor of graph[node]) {
      inDegree[neighbor]--;
      if (inDegree[neighbor] === 0) queue.push(neighbor);
    }
  }

  // If order has fewer than n nodes, there is a cycle
  return order.length === n ? order : [];
}
```

#### DFS-based Topological Sort

```javascript
function topologicalSortDFS(n, edges) {
  const graph = Array.from({ length: n }, () => []);
  for (const [u, v] of edges) graph[u].push(v);

  const visited = new Set();
  const stack = [];
  let hasCycle = false;
  const visiting = new Set(); // Track nodes in current DFS path

  function dfs(node) {
    if (hasCycle) return;
    if (visiting.has(node)) { hasCycle = true; return; }
    if (visited.has(node)) return;

    visiting.add(node);
    for (const neighbor of graph[node]) {
      dfs(neighbor);
    }
    visiting.delete(node);
    visited.add(node);
    stack.push(node);
  }

  for (let i = 0; i < n; i++) {
    if (!visited.has(i)) dfs(i);
  }

  return hasCycle ? [] : stack.reverse();
}
```

---

### Dijkstra's Algorithm

Finds the shortest path from a source vertex to all other vertices in a weighted graph with non-negative edge weights.

```javascript
function dijkstra(n, edges, source) {
  // Build adjacency list: graph[u] = [[v, weight], ...]
  const graph = Array.from({ length: n }, () => []);
  for (const [u, v, w] of edges) {
    graph[u].push([v, w]);
    graph[v].push([u, w]); // Remove for directed graph
  }

  const dist = Array(n).fill(Infinity);
  dist[source] = 0;

  // Min-heap: [distance, node]
  // Using a simple priority queue (for interviews, this is acceptable)
  const pq = [[0, source]];
  const visited = new Set();

  while (pq.length > 0) {
    // Extract minimum (sort-based for simplicity)
    pq.sort((a, b) => a[0] - b[0]);
    const [d, u] = pq.shift();

    if (visited.has(u)) continue;
    visited.add(u);

    for (const [v, weight] of graph[u]) {
      if (dist[u] + weight < dist[v]) {
        dist[v] = dist[u] + weight;
        pq.push([dist[v], v]);
      }
    }
  }

  return dist;
}
```

**With a proper MinHeap for O((V + E) log V):**

```javascript
class MinHeap {
  constructor() { this.heap = []; }

  push(item) {
    this.heap.push(item);
    this._bubbleUp(this.heap.length - 1);
  }

  pop() {
    const min = this.heap[0];
    const last = this.heap.pop();
    if (this.heap.length > 0) {
      this.heap[0] = last;
      this._sinkDown(0);
    }
    return min;
  }

  get size() { return this.heap.length; }

  _bubbleUp(i) {
    while (i > 0) {
      const parent = Math.floor((i - 1) / 2);
      if (this.heap[parent][0] <= this.heap[i][0]) break;
      [this.heap[parent], this.heap[i]] = [this.heap[i], this.heap[parent]];
      i = parent;
    }
  }

  _sinkDown(i) {
    const n = this.heap.length;
    while (true) {
      let smallest = i;
      const left = 2 * i + 1, right = 2 * i + 2;
      if (left < n && this.heap[left][0] < this.heap[smallest][0]) smallest = left;
      if (right < n && this.heap[right][0] < this.heap[smallest][0]) smallest = right;
      if (smallest === i) break;
      [this.heap[smallest], this.heap[i]] = [this.heap[i], this.heap[smallest]];
      i = smallest;
    }
  }
}

function dijkstraOptimized(n, edges, source) {
  const graph = Array.from({ length: n }, () => []);
  for (const [u, v, w] of edges) {
    graph[u].push([v, w]);
    graph[v].push([u, w]);
  }

  const dist = Array(n).fill(Infinity);
  dist[source] = 0;

  const pq = new MinHeap();
  pq.push([0, source]);

  while (pq.size > 0) {
    const [d, u] = pq.pop();
    if (d > dist[u]) continue; // Stale entry

    for (const [v, weight] of graph[u]) {
      if (dist[u] + weight < dist[v]) {
        dist[v] = dist[u] + weight;
        pq.push([dist[v], v]);
      }
    }
  }

  return dist;
}
```

**Time Complexity:** O((V + E) log V) with a proper heap
**Space Complexity:** O(V + E)

---

### Union-Find (Disjoint Set Union)

Efficiently tracks connected components. Supports near-constant-time union and find operations with path compression and union by rank.

```javascript
class UnionFind {
  constructor(n) {
    this.parent = Array.from({ length: n }, (_, i) => i);
    this.rank = Array(n).fill(0);
    this.count = n; // Number of connected components
  }

  // Find root with path compression
  find(x) {
    if (this.parent[x] !== x) {
      this.parent[x] = this.find(this.parent[x]); // Path compression
    }
    return this.parent[x];
  }

  // Union by rank - returns true if a merge occurred
  union(x, y) {
    const rootX = this.find(x);
    const rootY = this.find(y);

    if (rootX === rootY) return false; // Already connected

    // Attach smaller rank tree under larger rank tree
    if (this.rank[rootX] < this.rank[rootY]) {
      this.parent[rootX] = rootY;
    } else if (this.rank[rootX] > this.rank[rootY]) {
      this.parent[rootY] = rootX;
    } else {
      this.parent[rootY] = rootX;
      this.rank[rootX]++;
    }

    this.count--;
    return true;
  }

  connected(x, y) {
    return this.find(x) === this.find(y);
  }
}
```

**Time Complexity:** O(alpha(n)) per operation (nearly O(1) with both optimizations)
**Space Complexity:** O(n)

---

### Graph Problems

---

#### Problem 1: Number of Islands

**Problem:** Given a 2D grid of '1's (land) and '0's (water), count the number of islands. An island is surrounded by water and is formed by connecting adjacent lands horizontally or vertically.

**Approach:** Iterate through the grid. When a '1' is found, increment count and use DFS/BFS to mark all connected land cells as visited.

```javascript
function numIslands(grid) {
  if (!grid || grid.length === 0) return 0;

  const rows = grid.length;
  const cols = grid[0].length;
  let count = 0;

  function dfs(r, c) {
    // Boundary and water checks
    if (r < 0 || r >= rows || c < 0 || c >= cols || grid[r][c] === '0') {
      return;
    }

    grid[r][c] = '0'; // Mark as visited by sinking the island

    // Explore all 4 directions
    dfs(r + 1, c);
    dfs(r - 1, c);
    dfs(r, c + 1);
    dfs(r, c - 1);
  }

  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      if (grid[r][c] === '1') {
        count++;
        dfs(r, c);
      }
    }
  }

  return count;
}
```

**BFS alternative:**

```javascript
function numIslandsBFS(grid) {
  if (!grid || grid.length === 0) return 0;
  const rows = grid.length, cols = grid[0].length;
  let count = 0;
  const directions = [[1, 0], [-1, 0], [0, 1], [0, -1]];

  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      if (grid[r][c] === '1') {
        count++;
        grid[r][c] = '0';
        const queue = [[r, c]];

        while (queue.length > 0) {
          const [cr, cc] = queue.shift();
          for (const [dr, dc] of directions) {
            const nr = cr + dr, nc = cc + dc;
            if (nr >= 0 && nr < rows && nc >= 0 && nc < cols && grid[nr][nc] === '1') {
              grid[nr][nc] = '0';
              queue.push([nr, nc]);
            }
          }
        }
      }
    }
  }

  return count;
}
```

**Time Complexity:** O(m * n)
**Space Complexity:** O(m * n) worst case for DFS stack / BFS queue

---

#### Problem 2: Clone Graph

**Problem:** Given a reference of a node in a connected undirected graph, return a deep copy (clone) of the graph. Each node contains a value and a list of its neighbors.

**Approach:** Use a hash map to track already-cloned nodes (old node -> new node). DFS or BFS through the graph, cloning each unvisited node.

```javascript
// Graph node definition
class GraphNode {
  constructor(val, neighbors = []) {
    this.val = val;
    this.neighbors = neighbors;
  }
}

function cloneGraph(node) {
  if (!node) return null;

  const cloned = new Map(); // old node -> cloned node

  function dfs(original) {
    if (cloned.has(original)) return cloned.get(original);

    // Create clone
    const copy = new GraphNode(original.val);
    cloned.set(original, copy);

    // Clone all neighbors
    for (const neighbor of original.neighbors) {
      copy.neighbors.push(dfs(neighbor));
    }

    return copy;
  }

  return dfs(node);
}
```

**Time Complexity:** O(V + E)
**Space Complexity:** O(V)

---

#### Problem 3: Course Schedule (Cycle Detection)

**Problem:** There are numCourses courses labeled 0 to numCourses - 1. Some have prerequisites: prerequisites[i] = [a, b] means you must take b before a. Return true if you can finish all courses (i.e., no cycles in the prerequisite graph).

**Approach:** Build a directed graph and check for cycles using topological sort (Kahn's algorithm). If the topological order has fewer nodes than numCourses, a cycle exists.

```javascript
function canFinish(numCourses, prerequisites) {
  const graph = Array.from({ length: numCourses }, () => []);
  const inDegree = Array(numCourses).fill(0);

  // Build graph: edge from b -> a means b is a prerequisite for a
  for (const [a, b] of prerequisites) {
    graph[b].push(a);
    inDegree[a]++;
  }

  // Start with courses that have no prerequisites
  const queue = [];
  for (let i = 0; i < numCourses; i++) {
    if (inDegree[i] === 0) queue.push(i);
  }

  let completed = 0;
  while (queue.length > 0) {
    const course = queue.shift();
    completed++;

    for (const next of graph[course]) {
      inDegree[next]--;
      if (inDegree[next] === 0) queue.push(next);
    }
  }

  return completed === numCourses;
}
```

**DFS cycle detection approach:**

```javascript
function canFinishDFS(numCourses, prerequisites) {
  const graph = Array.from({ length: numCourses }, () => []);
  for (const [a, b] of prerequisites) graph[b].push(a);

  // 0 = unvisited, 1 = visiting (in current path), 2 = fully processed
  const state = Array(numCourses).fill(0);

  function hasCycle(node) {
    if (state[node] === 1) return true;  // Back edge found = cycle
    if (state[node] === 2) return false; // Already processed

    state[node] = 1; // Mark as visiting

    for (const neighbor of graph[node]) {
      if (hasCycle(neighbor)) return true;
    }

    state[node] = 2; // Mark as fully processed
    return false;
  }

  for (let i = 0; i < numCourses; i++) {
    if (hasCycle(i)) return false;
  }

  return true;
}
```

**Time Complexity:** O(V + E)
**Space Complexity:** O(V + E)

---

#### Problem 4: Word Ladder

**Problem:** Given two words (beginWord and endWord) and a word list, find the length of the shortest transformation sequence from beginWord to endWord, changing one letter at a time. Each transformed word must exist in the word list.

**Approach:** BFS from beginWord. For each word, try all possible single-character transformations. If a transformation exists in the word list, add it to the queue.

```javascript
function ladderLength(beginWord, endWord, wordList) {
  const wordSet = new Set(wordList);
  if (!wordSet.has(endWord)) return 0;

  const queue = [[beginWord, 1]]; // [word, steps]
  const visited = new Set([beginWord]);

  while (queue.length > 0) {
    const [word, steps] = queue.shift();

    for (let i = 0; i < word.length; i++) {
      // Try replacing each character with a-z
      for (let c = 97; c <= 122; c++) { // 'a' to 'z'
        const newWord = word.slice(0, i) + String.fromCharCode(c) + word.slice(i + 1);

        if (newWord === endWord) return steps + 1;

        if (wordSet.has(newWord) && !visited.has(newWord)) {
          visited.add(newWord);
          queue.push([newWord, steps + 1]);
        }
      }
    }
  }

  return 0; // No transformation sequence found
}
```

**Bidirectional BFS (optimization):**

```javascript
function ladderLengthBiDir(beginWord, endWord, wordList) {
  const wordSet = new Set(wordList);
  if (!wordSet.has(endWord)) return 0;

  let beginSet = new Set([beginWord]);
  let endSet = new Set([endWord]);
  let visited = new Set([beginWord, endWord]);
  let steps = 1;

  while (beginSet.size > 0 && endSet.size > 0) {
    // Always expand the smaller set
    if (beginSet.size > endSet.size) {
      [beginSet, endSet] = [endSet, beginSet];
    }

    const nextSet = new Set();
    for (const word of beginSet) {
      for (let i = 0; i < word.length; i++) {
        for (let c = 97; c <= 122; c++) {
          const newWord = word.slice(0, i) + String.fromCharCode(c) + word.slice(i + 1);

          if (endSet.has(newWord)) return steps + 1;

          if (wordSet.has(newWord) && !visited.has(newWord)) {
            visited.add(newWord);
            nextSet.add(newWord);
          }
        }
      }
    }

    beginSet = nextSet;
    steps++;
  }

  return 0;
}
```

**Time Complexity:** O(M^2 * N) where M = word length, N = word list size
**Space Complexity:** O(M * N)

---

#### Problem 5: Pacific Atlantic Water Flow

**Problem:** Given an m x n matrix of heights, return a list of cells from which water can flow to both the Pacific (top/left edges) and Atlantic (bottom/right edges) oceans. Water flows to adjacent cells with equal or lower height.

**Approach:** Instead of checking each cell, work backwards from the oceans. BFS/DFS from Pacific-bordering cells and Atlantic-bordering cells separately, going uphill. Cells reachable from both are the answer.

```javascript
function pacificAtlantic(heights) {
  if (!heights || heights.length === 0) return [];

  const rows = heights.length;
  const cols = heights[0].length;
  const pacific = Array.from({ length: rows }, () => Array(cols).fill(false));
  const atlantic = Array.from({ length: rows }, () => Array(cols).fill(false));
  const directions = [[1, 0], [-1, 0], [0, 1], [0, -1]];

  function dfs(r, c, reachable, prevHeight) {
    if (r < 0 || r >= rows || c < 0 || c >= cols) return;
    if (reachable[r][c]) return;        // Already visited
    if (heights[r][c] < prevHeight) return; // Water cannot flow uphill

    reachable[r][c] = true;

    for (const [dr, dc] of directions) {
      dfs(r + dr, c + dc, reachable, heights[r][c]);
    }
  }

  // Start DFS from ocean borders
  for (let r = 0; r < rows; r++) {
    dfs(r, 0, pacific, heights[r][0]);          // Left edge (Pacific)
    dfs(r, cols - 1, atlantic, heights[r][cols - 1]); // Right edge (Atlantic)
  }
  for (let c = 0; c < cols; c++) {
    dfs(0, c, pacific, heights[0][c]);          // Top edge (Pacific)
    dfs(rows - 1, c, atlantic, heights[rows - 1][c]); // Bottom edge (Atlantic)
  }

  // Collect cells reachable from both oceans
  const result = [];
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      if (pacific[r][c] && atlantic[r][c]) {
        result.push([r, c]);
      }
    }
  }

  return result;
}
```

**Time Complexity:** O(m * n)
**Space Complexity:** O(m * n)

---

#### Problem 6: Graph Valid Tree

**Problem:** Given n nodes labeled 0 to n-1 and a list of undirected edges, determine if these edges form a valid tree. A valid tree is a connected acyclic undirected graph.

**Approach:** A tree with n nodes has exactly n-1 edges and is fully connected. Check edge count, then verify connectivity with Union-Find or BFS/DFS.

```javascript
function validTree(n, edges) {
  // A tree must have exactly n - 1 edges
  if (edges.length !== n - 1) return false;

  // Check connectivity using Union-Find
  const uf = new UnionFind(n);

  for (const [u, v] of edges) {
    // If u and v are already connected, adding this edge creates a cycle
    if (!uf.union(u, v)) return false;
  }

  // Check that all nodes are in one component
  return uf.count === 1;
}
```

**BFS approach:**

```javascript
function validTreeBFS(n, edges) {
  if (edges.length !== n - 1) return false;

  const graph = Array.from({ length: n }, () => []);
  for (const [u, v] of edges) {
    graph[u].push(v);
    graph[v].push(u);
  }

  // BFS from node 0 to check if all nodes are reachable
  const visited = new Set([0]);
  const queue = [0];

  while (queue.length > 0) {
    const node = queue.shift();
    for (const neighbor of graph[node]) {
      if (!visited.has(neighbor)) {
        visited.add(neighbor);
        queue.push(neighbor);
      }
    }
  }

  return visited.size === n;
}
```

**Time Complexity:** O(V + E)
**Space Complexity:** O(V + E)

---

#### Problem 7: Number of Connected Components in an Undirected Graph

**Problem:** Given n nodes and a list of undirected edges, return the number of connected components.

**Approach:** Use Union-Find. Start with n components, each union reduces the count by 1.

```javascript
function countComponents(n, edges) {
  const uf = new UnionFind(n);

  for (const [u, v] of edges) {
    uf.union(u, v);
  }

  return uf.count;
}
```

**DFS approach:**

```javascript
function countComponentsDFS(n, edges) {
  const graph = Array.from({ length: n }, () => []);
  for (const [u, v] of edges) {
    graph[u].push(v);
    graph[v].push(u);
  }

  const visited = new Set();
  let components = 0;

  function dfs(node) {
    visited.add(node);
    for (const neighbor of graph[node]) {
      if (!visited.has(neighbor)) dfs(neighbor);
    }
  }

  for (let i = 0; i < n; i++) {
    if (!visited.has(i)) {
      components++;
      dfs(i);
    }
  }

  return components;
}
```

**Time Complexity:** O(V + E) for DFS, O(V * alpha(V)) for Union-Find
**Space Complexity:** O(V + E)

---

#### Problem 8: Shortest Path in Binary Matrix

**Problem:** Given an n x n binary matrix grid, return the length of the shortest clear path from top-left to bottom-right. A clear path consists of cells with value 0 and allows 8-directional movement.

**Approach:** BFS from (0,0). Each step explores all 8 directions. BFS guarantees the shortest path.

```javascript
function shortestPathBinaryMatrix(grid) {
  const n = grid.length;
  if (grid[0][0] !== 0 || grid[n - 1][n - 1] !== 0) return -1;

  const directions = [
    [-1, -1], [-1, 0], [-1, 1],
    [0, -1],           [0, 1],
    [1, -1],  [1, 0],  [1, 1]
  ];

  const queue = [[0, 0, 1]]; // [row, col, pathLength]
  grid[0][0] = 1; // Mark as visited

  while (queue.length > 0) {
    const [r, c, dist] = queue.shift();

    if (r === n - 1 && c === n - 1) return dist;

    for (const [dr, dc] of directions) {
      const nr = r + dr, nc = c + dc;
      if (nr >= 0 && nr < n && nc >= 0 && nc < n && grid[nr][nc] === 0) {
        grid[nr][nc] = 1; // Mark visited
        queue.push([nr, nc, dist + 1]);
      }
    }
  }

  return -1;
}
```

**Time Complexity:** O(n^2)
**Space Complexity:** O(n^2)

---

#### Problem 9: Detect Cycle in Directed / Undirected Graph

**Directed Graph - DFS with three-color marking:**

```javascript
function hasCycleDirected(n, edges) {
  const graph = Array.from({ length: n }, () => []);
  for (const [u, v] of edges) graph[u].push(v);

  // 0 = white (unvisited), 1 = gray (in progress), 2 = black (done)
  const color = Array(n).fill(0);

  function dfs(node) {
    color[node] = 1; // Mark gray (visiting)

    for (const neighbor of graph[node]) {
      if (color[neighbor] === 1) return true;  // Back edge = cycle
      if (color[neighbor] === 0 && dfs(neighbor)) return true;
    }

    color[node] = 2; // Mark black (fully processed)
    return false;
  }

  for (let i = 0; i < n; i++) {
    if (color[i] === 0 && dfs(i)) return true;
  }

  return false;
}
```

**Undirected Graph - DFS tracking parent to avoid false positive on the edge we came from:**

```javascript
function hasCycleUndirected(n, edges) {
  const graph = Array.from({ length: n }, () => []);
  for (const [u, v] of edges) {
    graph[u].push(v);
    graph[v].push(u);
  }

  const visited = new Set();

  function dfs(node, parent) {
    visited.add(node);

    for (const neighbor of graph[node]) {
      if (!visited.has(neighbor)) {
        if (dfs(neighbor, node)) return true;
      } else if (neighbor !== parent) {
        // Visited neighbor that is not the parent = cycle
        return true;
      }
    }

    return false;
  }

  for (let i = 0; i < n; i++) {
    if (!visited.has(i)) {
      if (dfs(i, -1)) return true;
    }
  }

  return false;
}
```

**Union-Find approach for undirected cycle detection:**

```javascript
function hasCycleUF(n, edges) {
  const uf = new UnionFind(n);
  for (const [u, v] of edges) {
    // If u and v are already in the same component, adding this edge creates a cycle
    if (!uf.union(u, v)) return true;
  }
  return false;
}
```

**Time Complexity:** O(V + E)
**Space Complexity:** O(V + E)

---

#### Problem 10: Alien Dictionary

**Problem:** Given a sorted list of words in an alien language, derive the order of characters in the alien alphabet. Return a string of the unique characters sorted in the alien order. If the order is invalid, return an empty string.

**Approach:** Compare adjacent words to derive ordering rules (edges in a directed graph). Then perform topological sort. If a cycle exists, the ordering is invalid.

```javascript
function alienOrder(words) {
  // Step 1: Initialize graph with all unique characters
  const graph = new Map();
  const inDegree = new Map();

  for (const word of words) {
    for (const ch of word) {
      if (!graph.has(ch)) {
        graph.set(ch, new Set());
        inDegree.set(ch, 0);
      }
    }
  }

  // Step 2: Build edges by comparing adjacent words
  for (let i = 0; i < words.length - 1; i++) {
    const w1 = words[i];
    const w2 = words[i + 1];
    const minLen = Math.min(w1.length, w2.length);

    // Edge case: if w1 is a prefix of w2 but longer, the order is invalid
    // e.g., ["abc", "ab"] is invalid
    if (w1.length > w2.length && w1.startsWith(w2)) return "";

    for (let j = 0; j < minLen; j++) {
      if (w1[j] !== w2[j]) {
        // w1[j] comes before w2[j] in alien alphabet
        if (!graph.get(w1[j]).has(w2[j])) {
          graph.get(w1[j]).add(w2[j]);
          inDegree.set(w2[j], inDegree.get(w2[j]) + 1);
        }
        break; // Only the first difference matters
      }
    }
  }

  // Step 3: Topological sort (Kahn's algorithm)
  const queue = [];
  for (const [ch, deg] of inDegree) {
    if (deg === 0) queue.push(ch);
  }

  const result = [];
  while (queue.length > 0) {
    const ch = queue.shift();
    result.push(ch);

    for (const neighbor of graph.get(ch)) {
      inDegree.set(neighbor, inDegree.get(neighbor) - 1);
      if (inDegree.get(neighbor) === 0) queue.push(neighbor);
    }
  }

  // If not all characters are in result, there is a cycle
  if (result.length !== graph.size) return "";

  return result.join("");
}
```

**Time Complexity:** O(C) where C = total number of characters in all words
**Space Complexity:** O(U + E) where U = number of unique characters, E = number of edges

---

## Quick Reference: Choosing the Right Graph Algorithm

| Problem Type | Algorithm | Time |
|---|---|---|
| Shortest path (unweighted) | BFS | O(V + E) |
| Shortest path (weighted, non-negative) | Dijkstra | O((V + E) log V) |
| Shortest path (negative weights) | Bellman-Ford | O(V * E) |
| Cycle detection (directed) | DFS with coloring | O(V + E) |
| Cycle detection (undirected) | Union-Find or DFS | O(V + E) |
| Topological ordering | Kahn's BFS or DFS | O(V + E) |
| Connected components | Union-Find or DFS | O(V + E) |
| Minimum spanning tree | Kruskal's (Union-Find) or Prim's | O(E log E) |

---

## Key Interview Tips

1. **Trees:** Always clarify if the tree is a BST or generic binary tree. BST properties unlock optimized approaches.
2. **Tree traversal:** Most tree problems reduce to choosing the right traversal (inorder for BST sorted access, preorder for structure, postorder for bottom-up computation, level-order for breadth).
3. **Graphs:** Always ask about directed vs. undirected, weighted vs. unweighted, and whether cycles are possible.
4. **Grid problems are graph problems.** The grid is an implicit graph; each cell is a node with up to 4 (or 8) neighbors.
5. **BFS = shortest path in unweighted graphs.** If the problem asks for minimum steps or shortest distance with uniform costs, BFS is the answer.
6. **Union-Find** is the go-to for connectivity queries and incremental edge addition. It also cleanly detects cycles in undirected graphs.
7. **Topological sort** is the standard tool for dependency ordering and detecting cycles in directed graphs.
