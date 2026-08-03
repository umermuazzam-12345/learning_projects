# Lesson 35: Number of Islands

## Problem Statement

Given an `m x n` 2D grid of characters where `'1'` represents land and `'0'` represents water, return the **number of islands**.

An island is surrounded by water and is formed by connecting adjacent land cells horizontally or vertically. You may assume all four edges of the grid are surrounded by water.

### Examples

**Example 1:**
```
Input: grid = [
  ["1","1","1","1","0"],
  ["1","1","0","1","0"],
  ["1","1","0","0","0"],
  ["0","0","0","0","0"]
]
Output: 1
```

**Example 2:**
```
Input: grid = [
  ["1","1","0","0","0"],
  ["1","1","0","0","0"],
  ["0","0","1","0","0"],
  ["0","0","0","1","1"]
]
Output: 3
```

**Example 3:**
```
Input: grid = [
  ["1","0","1"],
  ["0","1","0"],
  ["1","0","1"]
]
Output: 5
Explanation: Each '1' is isolated — no two are adjacent.
```

---

## Step-by-Step Approach

### Core Idea

Treat the grid as a graph where each `'1'` cell is a node connected to its 4-directional neighbors (up, down, left, right) that are also `'1'`. An island is a connected component of `'1'` cells. Count the connected components.

### Approach 1: DFS (Flood Fill)

1. Iterate through every cell in the grid.
2. When you find a `'1'` (unvisited land):
   - Increment the island count.
   - Start a DFS from that cell, marking every connected `'1'` as visited (change it to `'0'` or use a visited set).
3. After the DFS completes, all cells of that island are marked. Continue scanning.
4. Return the island count.

Marking visited cells by changing `'1'` to `'0'` avoids extra space for a visited set.

### Approach 2: BFS (Flood Fill)

Same logic as DFS, but use a queue instead of recursion:

1. When you find a `'1'`, increment count and add it to a queue.
2. While the queue is not empty, dequeue a cell, mark it, and enqueue all unvisited `'1'` neighbors.
3. Continue scanning the grid.

---

## Solution in JavaScript

### DFS

```javascript
function numIslands(grid) {
    if (grid.length === 0) return 0;

    const rows = grid.length;
    const cols = grid[0].length;
    let count = 0;

    function dfs(r, c) {
        // Boundary check and water check
        if (r < 0 || r >= rows || c < 0 || c >= cols || grid[r][c] === '0') {
            return;
        }

        // Mark as visited by sinking the land
        grid[r][c] = '0';

        // Explore all 4 directions
        dfs(r + 1, c); // down
        dfs(r - 1, c); // up
        dfs(r, c + 1); // right
        dfs(r, c - 1); // left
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

### BFS

```javascript
function numIslands(grid) {
    if (grid.length === 0) return 0;

    const rows = grid.length;
    const cols = grid[0].length;
    const directions = [[1, 0], [-1, 0], [0, 1], [0, -1]];
    let count = 0;

    for (let r = 0; r < rows; r++) {
        for (let c = 0; c < cols; c++) {
            if (grid[r][c] === '1') {
                count++;
                grid[r][c] = '0'; // Mark before enqueueing
                const queue = [[r, c]];

                while (queue.length > 0) {
                    const [cr, cc] = queue.shift();

                    for (const [dr, dc] of directions) {
                        const nr = cr + dr;
                        const nc = cc + dc;

                        if (nr >= 0 && nr < rows && nc >= 0 && nc < cols
                            && grid[nr][nc] === '1') {
                            grid[nr][nc] = '0'; // Mark before enqueueing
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

---

## Solution in Python

### DFS

```python
def num_islands(grid):
    if not grid:
        return 0

    rows, cols = len(grid), len(grid[0])
    count = 0

    def dfs(r, c):
        # Boundary check and water check
        if r < 0 or r >= rows or c < 0 or c >= cols or grid[r][c] == '0':
            return

        # Mark as visited by sinking the land
        grid[r][c] = '0'

        # Explore all 4 directions
        dfs(r + 1, c)  # down
        dfs(r - 1, c)  # up
        dfs(r, c + 1)  # right
        dfs(r, c - 1)  # left

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == '1':
                count += 1
                dfs(r, c)

    return count
```

### BFS

```python
from collections import deque

def num_islands(grid):
    if not grid:
        return 0

    rows, cols = len(grid), len(grid[0])
    directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    count = 0

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == '1':
                count += 1
                grid[r][c] = '0'  # Mark before enqueueing
                queue = deque([(r, c)])

                while queue:
                    cr, cc = queue.popleft()

                    for dr, dc in directions:
                        nr, nc = cr + dr, cc + dc

                        if (0 <= nr < rows and 0 <= nc < cols
                                and grid[nr][nc] == '1'):
                            grid[nr][nc] = '0'  # Mark before enqueueing
                            queue.append((nr, nc))

    return count
```

---

## Walkthrough Example

Using Example 2:

```
Grid:
  ["1","1","0","0","0"],
  ["1","1","0","0","0"],
  ["0","0","1","0","0"],
  ["0","0","0","1","1"]
```

### DFS Trace

```
Scan (0,0): grid[0][0] = '1' -> count = 1, start DFS

  DFS(0,0): mark '0', explore neighbors
    DFS(1,0): mark '0', explore neighbors
      DFS(2,0): grid = '0', return
      DFS(0,0): already '0', return
      DFS(1,1): mark '0', explore neighbors
        DFS(2,1): grid = '0', return
        DFS(0,1): mark '0', explore neighbors
          DFS(0,0): already '0', return
          DFS(0,2): grid = '0', return
          ... all neighbors visited
        DFS(1,2): grid = '0', return
        DFS(1,0): already '0', return
      DFS(1,-1): out of bounds, return
    DFS(-1,0): out of bounds, return
    DFS(0,1): already '0'
    DFS(0,-1): out of bounds

  Grid after island 1:
    ["0","0","0","0","0"],
    ["0","0","0","0","0"],
    ["0","0","1","0","0"],
    ["0","0","0","1","1"]

Scan continues...
Scan (2,2): grid[2][2] = '1' -> count = 2, start DFS
  DFS(2,2): mark '0', no '1' neighbors
  
  Grid after island 2:
    ["0","0","0","0","0"],
    ["0","0","0","0","0"],
    ["0","0","0","0","0"],
    ["0","0","0","1","1"]

Scan (3,3): grid[3][3] = '1' -> count = 3, start DFS
  DFS(3,3): mark '0'
    DFS(3,4): mark '0', no more '1' neighbors

  Grid after island 3:
    ["0","0","0","0","0"],
    ["0","0","0","0","0"],
    ["0","0","0","0","0"],
    ["0","0","0","0","0"]

Scan finishes -> return 3
```

---

## Complexity Analysis

| Approach | Time Complexity | Space Complexity | Notes                                        |
|----------|-----------------|------------------|----------------------------------------------|
| DFS      | O(m * n)        | O(m * n)         | Worst case recursion depth for all-land grid |
| BFS      | O(m * n)        | O(min(m, n))     | Queue size bounded by the grid's shorter side |

- **m** = number of rows, **n** = number of columns
- Both approaches visit each cell at most once.
- DFS space is worst-case O(m * n) due to recursion stack if the entire grid is land (a single long snake path).
- BFS queue size is bounded by O(min(m, n)) because the "frontier" of BFS on a grid forms a diagonal-like band.

---

## Key Takeaways

1. **This is the classic "connected components on a grid" problem.** The pattern of scanning + flood-fill applies to dozens of problems: surrounded regions, max area of island, rotting oranges, walls and gates, etc.
2. **Marking visited cells by modifying the grid** (`'1'` to `'0'`) avoids extra space. If you cannot modify the input, use a separate `visited` set.
3. **Mark cells as visited BEFORE adding to the queue (BFS)** or immediately upon entering (DFS). Failing to do this causes cells to be added multiple times, wasting time and memory.
4. **The directions array pattern** `[(1,0),(-1,0),(0,1),(0,-1)]` is a clean way to handle 4-directional movement. For 8-directional (including diagonals), add the four diagonal pairs.
5. **DFS can hit recursion limits on large grids** in Python (default limit ~1000). For very large grids, either use BFS or increase the recursion limit with `sys.setrecursionlimit()`.
6. **Think of grid problems as graph problems.** Each cell is a node; edges connect adjacent cells meeting some condition. This mental model makes it easier to apply standard graph algorithms.
