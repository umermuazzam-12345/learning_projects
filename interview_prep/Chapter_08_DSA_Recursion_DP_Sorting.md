# Chapter 8: Recursion, Dynamic Programming, Sorting & Searching

---

## Part 1: Recursion & Backtracking

### How to Think Recursively

Recursion solves a problem by breaking it into smaller subproblems of the same structure. Every recursive solution needs:

1. **Base case** - The simplest instance that can be answered directly (stops the recursion).
2. **Recursive case** - Reduce the problem, make a recursive call, and combine the result.
3. **Progress toward base case** - Each recursive call must move closer to the base case.

**Mental model:** "Assume the recursive call works correctly for smaller inputs. How do I use that to solve the current input?"

**Common pitfalls:**
- Missing or incorrect base case (infinite recursion / stack overflow)
- Not returning the result of the recursive call
- Mutating shared state without proper backtracking

---

### Backtracking Template

Backtracking is recursion with constraint pruning. Explore a choice, recurse, then undo the choice (backtrack) before trying the next option.

```javascript
function backtrack(result, current, choices, ...otherParams) {
  // Base case: found a valid solution
  if (isSolution(current)) {
    result.push([...current]); // Add a copy
    return;
  }

  for (const choice of choices) {
    // Pruning: skip invalid choices
    if (!isValid(choice)) continue;

    // Make the choice
    current.push(choice);
    markUsed(choice);

    // Recurse with updated state
    backtrack(result, current, choices, ...otherParams);

    // Undo the choice (backtrack)
    current.pop();
    unmarkUsed(choice);
  }
}
```

**Key insight:** The structure is always the same. What changes is:
- What constitutes a "solution" (base case)
- What the "choices" are at each step
- What constraints prune invalid branches

---

### Recursion & Backtracking Problems

---

#### Problem 1: Subsets

**Problem:** Given an integer array nums of unique elements, return all possible subsets (the power set). The solution must not contain duplicate subsets.

**Approach:** At each element, choose to include it or exclude it. Alternatively, iterate and for each position, add the element and recurse on the remaining.

```javascript
function subsets(nums) {
  const result = [];

  function backtrack(start, current) {
    // Every partial combination is a valid subset
    result.push([...current]);

    for (let i = start; i < nums.length; i++) {
      current.push(nums[i]);          // Include nums[i]
      backtrack(i + 1, current);      // Recurse with next elements
      current.pop();                   // Backtrack
    }
  }

  backtrack(0, []);
  return result;
}
```

**Iterative approach:**

```javascript
function subsetsIterative(nums) {
  const result = [[]];
  for (const num of nums) {
    const len = result.length;
    for (let i = 0; i < len; i++) {
      result.push([...result[i], num]);
    }
  }
  return result;
}
```

**Time Complexity:** O(n * 2^n) - 2^n subsets, each takes O(n) to copy
**Space Complexity:** O(n) for recursion depth (output not counted)

---

#### Problem 2: Permutations

**Problem:** Given an array nums of distinct integers, return all possible permutations.

**Approach:** For each position, try every unused number. Track which numbers are used with a boolean array or set.

```javascript
function permute(nums) {
  const result = [];
  const used = Array(nums.length).fill(false);

  function backtrack(current) {
    // Base case: permutation is complete
    if (current.length === nums.length) {
      result.push([...current]);
      return;
    }

    for (let i = 0; i < nums.length; i++) {
      if (used[i]) continue; // Skip used numbers

      current.push(nums[i]);
      used[i] = true;

      backtrack(current);

      current.pop();         // Backtrack
      used[i] = false;
    }
  }

  backtrack([]);
  return result;
}
```

**Swap-based approach (in-place):**

```javascript
function permuteSwap(nums) {
  const result = [];

  function backtrack(start) {
    if (start === nums.length) {
      result.push([...nums]);
      return;
    }

    for (let i = start; i < nums.length; i++) {
      [nums[start], nums[i]] = [nums[i], nums[start]]; // Swap
      backtrack(start + 1);
      [nums[start], nums[i]] = [nums[i], nums[start]]; // Swap back
    }
  }

  backtrack(0);
  return result;
}
```

**Time Complexity:** O(n! * n)
**Space Complexity:** O(n)

---

#### Problem 3: Combination Sum

**Problem:** Given an array of distinct integers candidates and a target integer, return all unique combinations of candidates where the chosen numbers sum to target. The same number may be used unlimited times.

**Approach:** Backtrack with a start index (to avoid duplicate combinations). At each step, either include the current candidate again or move to the next one.

```javascript
function combinationSum(candidates, target) {
  const result = [];

  function backtrack(start, remaining, current) {
    if (remaining === 0) {
      result.push([...current]); // Found a valid combination
      return;
    }
    if (remaining < 0) return; // Exceeded target

    for (let i = start; i < candidates.length; i++) {
      current.push(candidates[i]);
      // Pass i (not i+1) because we can reuse the same element
      backtrack(i, remaining - candidates[i], current);
      current.pop(); // Backtrack
    }
  }

  backtrack(0, target, []);
  return result;
}
```

**Time Complexity:** O(n^(T/M)) where T = target, M = minimum candidate value
**Space Complexity:** O(T/M) for recursion depth

---

#### Problem 4: N-Queens

**Problem:** Place n queens on an n x n chessboard such that no two queens threaten each other. Return all distinct solutions.

**Approach:** Place queens row by row. For each row, try each column. Check if the placement is valid (no conflict with existing queens in the same column or diagonals). Use sets to track occupied columns and diagonals.

```javascript
function solveNQueens(n) {
  const result = [];
  const board = Array.from({ length: n }, () => Array(n).fill('.'));
  const cols = new Set();
  const diag1 = new Set(); // row - col (top-left to bottom-right diagonals)
  const diag2 = new Set(); // row + col (top-right to bottom-left diagonals)

  function backtrack(row) {
    if (row === n) {
      // Convert board to string format
      result.push(board.map(r => r.join('')));
      return;
    }

    for (let col = 0; col < n; col++) {
      // Check if this position is under attack
      if (cols.has(col) || diag1.has(row - col) || diag2.has(row + col)) {
        continue;
      }

      // Place queen
      board[row][col] = 'Q';
      cols.add(col);
      diag1.add(row - col);
      diag2.add(row + col);

      backtrack(row + 1);

      // Remove queen (backtrack)
      board[row][col] = '.';
      cols.delete(col);
      diag1.delete(row - col);
      diag2.delete(row + col);
    }
  }

  backtrack(0);
  return result;
}
```

**Time Complexity:** O(n!) - at most n choices for row 0, n-1 for row 1, etc.
**Space Complexity:** O(n^2) for the board

---

#### Problem 5: Word Search

**Problem:** Given an m x n grid of characters board and a string word, return true if word exists in the grid. The word can be constructed from adjacent cells (horizontal/vertical), and each cell may be used at most once.

**Approach:** Try starting from every cell. DFS with backtracking, marking cells as visited during the current path.

```javascript
function exist(board, word) {
  const rows = board.length;
  const cols = board[0].length;
  const directions = [[1, 0], [-1, 0], [0, 1], [0, -1]];

  function dfs(r, c, index) {
    // All characters matched
    if (index === word.length) return true;

    // Boundary, already visited, or character mismatch
    if (r < 0 || r >= rows || c < 0 || c >= cols) return false;
    if (board[r][c] !== word[index]) return false;

    // Mark as visited by temporarily changing the character
    const temp = board[r][c];
    board[r][c] = '#';

    // Explore all 4 directions
    for (const [dr, dc] of directions) {
      if (dfs(r + dr, c + dc, index + 1)) return true;
    }

    // Backtrack: restore the character
    board[r][c] = temp;
    return false;
  }

  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      if (dfs(r, c, 0)) return true;
    }
  }

  return false;
}
```

**Time Complexity:** O(m * n * 3^L) where L = word length (3 directions after first move since we cannot revisit)
**Space Complexity:** O(L) for recursion depth

---

#### Problem 6: Sudoku Solver

**Problem:** Write a program to solve a Sudoku puzzle by filling the empty cells. Each row, column, and 3x3 sub-box must contain the digits 1-9 with no repetition.

**Approach:** Find an empty cell, try digits 1-9, validate, recurse. If no digit works, backtrack.

```javascript
function solveSudoku(board) {
  function isValid(board, row, col, num) {
    const char = String(num);
    // Check row
    for (let c = 0; c < 9; c++) {
      if (board[row][c] === char) return false;
    }
    // Check column
    for (let r = 0; r < 9; r++) {
      if (board[r][col] === char) return false;
    }
    // Check 3x3 box
    const boxRow = Math.floor(row / 3) * 3;
    const boxCol = Math.floor(col / 3) * 3;
    for (let r = boxRow; r < boxRow + 3; r++) {
      for (let c = boxCol; c < boxCol + 3; c++) {
        if (board[r][c] === char) return false;
      }
    }
    return true;
  }

  function solve() {
    for (let r = 0; r < 9; r++) {
      for (let c = 0; c < 9; c++) {
        if (board[r][c] === '.') {
          for (let num = 1; num <= 9; num++) {
            if (isValid(board, r, c, num)) {
              board[r][c] = String(num);
              if (solve()) return true;
              board[r][c] = '.'; // Backtrack
            }
          }
          return false; // No valid digit found, trigger backtrack
        }
      }
    }
    return true; // All cells filled
  }

  solve();
}
```

**Time Complexity:** O(9^(empty cells)) worst case, but pruning makes it much faster
**Space Complexity:** O(81) for the board + O(empty cells) for recursion

---

#### Problem 7: Letter Combinations of a Phone Number

**Problem:** Given a string containing digits from 2-9, return all possible letter combinations that the number could represent (like a phone keypad).

**Approach:** Map each digit to its letters. Backtrack through each digit, appending each possible letter.

```javascript
function letterCombinations(digits) {
  if (!digits || digits.length === 0) return [];

  const phoneMap = {
    '2': 'abc', '3': 'def', '4': 'ghi', '5': 'jkl',
    '6': 'mno', '7': 'pqrs', '8': 'tuv', '9': 'wxyz'
  };

  const result = [];

  function backtrack(index, current) {
    if (index === digits.length) {
      result.push(current);
      return;
    }

    const letters = phoneMap[digits[index]];
    for (const letter of letters) {
      backtrack(index + 1, current + letter);
    }
  }

  backtrack(0, '');
  return result;
}
```

**Iterative BFS-like approach:**

```javascript
function letterCombinationsIterative(digits) {
  if (!digits || digits.length === 0) return [];

  const phoneMap = {
    '2': 'abc', '3': 'def', '4': 'ghi', '5': 'jkl',
    '6': 'mno', '7': 'pqrs', '8': 'tuv', '9': 'wxyz'
  };

  let result = [''];

  for (const digit of digits) {
    const next = [];
    for (const combo of result) {
      for (const letter of phoneMap[digit]) {
        next.push(combo + letter);
      }
    }
    result = next;
  }

  return result;
}
```

**Time Complexity:** O(4^n * n) where n = digits length (4 for digits like 7 and 9)
**Space Complexity:** O(n) for recursion depth

---

#### Problem 8: Generate Parentheses

**Problem:** Given n pairs of parentheses, write a function to generate all combinations of well-formed parentheses.

**Approach:** Backtrack. At each step, we can add '(' if we have not used all n, and ')' if the count of ')' is less than count of '('.

```javascript
function generateParenthesis(n) {
  const result = [];

  function backtrack(current, open, close) {
    // Base case: used all parentheses
    if (current.length === 2 * n) {
      result.push(current);
      return;
    }

    // Can add '(' if we have not used all n
    if (open < n) {
      backtrack(current + '(', open + 1, close);
    }

    // Can add ')' if it would not exceed open count
    if (close < open) {
      backtrack(current + ')', open, close + 1);
    }
  }

  backtrack('', 0, 0);
  return result;
}
```

**Time Complexity:** O(4^n / sqrt(n)) - the nth Catalan number
**Space Complexity:** O(n) for recursion depth

---

## Part 2: Dynamic Programming

### Memoization vs Tabulation

**Memoization (Top-Down):**
- Start from the original problem and break it down recursively
- Cache results of subproblems to avoid recomputation
- Uses recursion + hash map or array cache

```javascript
// Example: Fibonacci with memoization
function fibMemo(n, memo = {}) {
  if (n <= 1) return n;
  if (memo[n] !== undefined) return memo[n];
  memo[n] = fibMemo(n - 1, memo) + fibMemo(n - 2, memo);
  return memo[n];
}
```

**Tabulation (Bottom-Up):**
- Start from the smallest subproblems and build up
- Fill a table iteratively
- Usually more space-efficient (can often optimize to O(1) space)

```javascript
// Example: Fibonacci with tabulation
function fibTab(n) {
  if (n <= 1) return n;
  let prev2 = 0, prev1 = 1;
  for (let i = 2; i <= n; i++) {
    const current = prev1 + prev2;
    prev2 = prev1;
    prev1 = current;
  }
  return prev1;
}
```

| Aspect | Memoization | Tabulation |
|---|---|---|
| Direction | Top-down | Bottom-up |
| Implementation | Recursive + cache | Iterative + table |
| Subproblems solved | Only those needed | All subproblems |
| Stack overflow risk | Yes (deep recursion) | No |
| Space optimization | Harder | Easier |
| Easier to write | Often yes | Sometimes |

---

### Common DP Patterns

#### 1. 0/1 Knapsack Pattern
Each item can be used at most once. Decide to include or exclude each item.
- 0/1 Knapsack, Subset Sum, Equal Partition, Target Sum

#### 2. Unbounded Knapsack Pattern
Each item can be used unlimited times.
- Coin Change, Rod Cutting, Unbounded Knapsack

#### 3. Longest Common Subsequence (LCS) Pattern
Compare two sequences.
- LCS, Edit Distance, Minimum Deletions to Make Sorted

#### 4. Longest Increasing Subsequence (LIS) Pattern
Find optimal subsequences in a single sequence.
- LIS, Maximum Sum Increasing Subsequence, Russian Doll Envelopes

#### 5. Grid/Matrix Pattern
Traverse a grid finding optimal paths or counting ways.
- Unique Paths, Minimum Path Sum, Dungeon Game

#### 6. String DP Pattern
Operations on strings involving substrings or subsequences.
- Word Break, Palindrome Partitioning, Decode Ways

---

### Dynamic Programming Problems

---

#### Problem 1: Climbing Stairs

**Problem:** You are climbing a staircase with n steps. Each time you can climb 1 or 2 steps. In how many distinct ways can you reach the top?

**Approach:** dp[i] = number of ways to reach step i = dp[i-1] + dp[i-2]. This is the Fibonacci sequence.

```javascript
// Tabulation with space optimization
function climbStairs(n) {
  if (n <= 2) return n;
  let prev2 = 1; // ways to reach step 1
  let prev1 = 2; // ways to reach step 2

  for (let i = 3; i <= n; i++) {
    const current = prev1 + prev2;
    prev2 = prev1;
    prev1 = current;
  }

  return prev1;
}
```

**Memoization approach:**

```javascript
function climbStairsMemo(n, memo = {}) {
  if (n <= 2) return n;
  if (memo[n]) return memo[n];
  memo[n] = climbStairsMemo(n - 1, memo) + climbStairsMemo(n - 2, memo);
  return memo[n];
}
```

**Time Complexity:** O(n)
**Space Complexity:** O(1) tabulation / O(n) memoization

---

#### Problem 2: House Robber

**Problem:** Given an array representing money at each house, find the maximum amount you can rob without robbing two adjacent houses.

**Approach:** At each house, decide to rob it (add its value to the best from two houses back) or skip it (take the best from the previous house). dp[i] = max(dp[i-1], dp[i-2] + nums[i]).

```javascript
function rob(nums) {
  if (nums.length === 0) return 0;
  if (nums.length === 1) return nums[0];

  let prev2 = 0; // max money robbing up to i-2
  let prev1 = 0; // max money robbing up to i-1

  for (const num of nums) {
    const current = Math.max(prev1, prev2 + num);
    prev2 = prev1;
    prev1 = current;
  }

  return prev1;
}
```

**Time Complexity:** O(n)
**Space Complexity:** O(1)

---

#### Problem 3: Coin Change

**Problem:** Given coins of different denominations and a total amount, find the fewest number of coins needed to make up that amount. Return -1 if not possible.

**Approach:** Unbounded knapsack pattern. dp[amount] = minimum coins to make that amount. For each amount, try every coin denomination.

```javascript
function coinChange(coins, amount) {
  // dp[i] = min coins to make amount i
  const dp = Array(amount + 1).fill(Infinity);
  dp[0] = 0; // Base case: 0 coins for amount 0

  for (let i = 1; i <= amount; i++) {
    for (const coin of coins) {
      if (coin <= i && dp[i - coin] !== Infinity) {
        dp[i] = Math.min(dp[i], dp[i - coin] + 1);
      }
    }
  }

  return dp[amount] === Infinity ? -1 : dp[amount];
}
```

**Time Complexity:** O(amount * coins.length)
**Space Complexity:** O(amount)

---

#### Problem 4: Longest Common Subsequence

**Problem:** Given two strings text1 and text2, return the length of their longest common subsequence.

**Approach:** 2D DP. If characters match, extend the LCS from both strings minus one character. If not, take the max of either string minus one character.

```javascript
function longestCommonSubsequence(text1, text2) {
  const m = text1.length, n = text2.length;
  // dp[i][j] = LCS length of text1[0..i-1] and text2[0..j-1]
  const dp = Array.from({ length: m + 1 }, () => Array(n + 1).fill(0));

  for (let i = 1; i <= m; i++) {
    for (let j = 1; j <= n; j++) {
      if (text1[i - 1] === text2[j - 1]) {
        dp[i][j] = dp[i - 1][j - 1] + 1; // Characters match
      } else {
        dp[i][j] = Math.max(dp[i - 1][j], dp[i][j - 1]); // Skip one
      }
    }
  }

  return dp[m][n];
}
```

**Space-optimized (two rows):**

```javascript
function lcsOptimized(text1, text2) {
  const m = text1.length, n = text2.length;
  let prev = Array(n + 1).fill(0);
  let curr = Array(n + 1).fill(0);

  for (let i = 1; i <= m; i++) {
    for (let j = 1; j <= n; j++) {
      if (text1[i - 1] === text2[j - 1]) {
        curr[j] = prev[j - 1] + 1;
      } else {
        curr[j] = Math.max(prev[j], curr[j - 1]);
      }
    }
    [prev, curr] = [curr, Array(n + 1).fill(0)];
  }

  return prev[n];
}
```

**Time Complexity:** O(m * n)
**Space Complexity:** O(m * n) standard / O(n) optimized

---

#### Problem 5: Longest Increasing Subsequence

**Problem:** Given an integer array nums, return the length of the longest strictly increasing subsequence.

**Approach 1 - DP:** dp[i] = length of LIS ending at index i. For each element, check all previous elements.

```javascript
function lengthOfLIS(nums) {
  const n = nums.length;
  const dp = Array(n).fill(1); // Every element is an LIS of length 1

  for (let i = 1; i < n; i++) {
    for (let j = 0; j < i; j++) {
      if (nums[j] < nums[i]) {
        dp[i] = Math.max(dp[i], dp[j] + 1);
      }
    }
  }

  return Math.max(...dp);
}
// Time: O(n^2), Space: O(n)
```

**Approach 2 - Binary Search (Patience Sorting):**

```javascript
function lengthOfLISBinarySearch(nums) {
  // tails[i] = smallest tail element for an increasing subsequence of length i+1
  const tails = [];

  for (const num of nums) {
    // Binary search for the position to insert/replace
    let lo = 0, hi = tails.length;
    while (lo < hi) {
      const mid = Math.floor((lo + hi) / 2);
      if (tails[mid] < num) lo = mid + 1;
      else hi = mid;
    }

    tails[lo] = num;
    // If lo === tails.length, num extends the longest subsequence
    // Otherwise, num replaces an element to keep tails optimal
  }

  return tails.length;
}
// Time: O(n log n), Space: O(n)
```

---

#### Problem 6: 0/1 Knapsack

**Problem:** Given n items, each with a weight and value, and a knapsack with capacity W, find the maximum value you can carry without exceeding the weight capacity. Each item can be used at most once.

**Approach:** dp[i][w] = max value using first i items with capacity w. For each item, either include it or skip it.

```javascript
function knapsack(weights, values, capacity) {
  const n = weights.length;
  // dp[i][w] = max value with first i items and capacity w
  const dp = Array.from({ length: n + 1 }, () => Array(capacity + 1).fill(0));

  for (let i = 1; i <= n; i++) {
    for (let w = 0; w <= capacity; w++) {
      // Option 1: Skip item i
      dp[i][w] = dp[i - 1][w];

      // Option 2: Include item i (if it fits)
      if (weights[i - 1] <= w) {
        dp[i][w] = Math.max(
          dp[i][w],
          dp[i - 1][w - weights[i - 1]] + values[i - 1]
        );
      }
    }
  }

  return dp[n][capacity];
}
```

**Space-optimized (1D array, iterate capacity in reverse):**

```javascript
function knapsackOptimized(weights, values, capacity) {
  const dp = Array(capacity + 1).fill(0);

  for (let i = 0; i < weights.length; i++) {
    // Traverse capacity in REVERSE to avoid using same item twice
    for (let w = capacity; w >= weights[i]; w--) {
      dp[w] = Math.max(dp[w], dp[w - weights[i]] + values[i]);
    }
  }

  return dp[capacity];
}
```

**Time Complexity:** O(n * W)
**Space Complexity:** O(n * W) standard / O(W) optimized

---

#### Problem 7: Edit Distance

**Problem:** Given two strings word1 and word2, return the minimum number of operations (insert, delete, replace) required to convert word1 into word2.

**Approach:** 2D DP. dp[i][j] = min edits to convert word1[0..i-1] to word2[0..j-1]. If characters match, no operation needed. Otherwise, take the minimum of insert, delete, or replace (each costs 1).

```javascript
function minDistance(word1, word2) {
  const m = word1.length, n = word2.length;
  // dp[i][j] = edit distance between word1[0..i-1] and word2[0..j-1]
  const dp = Array.from({ length: m + 1 }, () => Array(n + 1).fill(0));

  // Base cases: converting to/from empty string
  for (let i = 0; i <= m; i++) dp[i][0] = i; // Delete all characters
  for (let j = 0; j <= n; j++) dp[0][j] = j; // Insert all characters

  for (let i = 1; i <= m; i++) {
    for (let j = 1; j <= n; j++) {
      if (word1[i - 1] === word2[j - 1]) {
        dp[i][j] = dp[i - 1][j - 1]; // Characters match, no operation
      } else {
        dp[i][j] = 1 + Math.min(
          dp[i - 1][j],     // Delete from word1
          dp[i][j - 1],     // Insert into word1
          dp[i - 1][j - 1]  // Replace in word1
        );
      }
    }
  }

  return dp[m][n];
}
```

**Time Complexity:** O(m * n)
**Space Complexity:** O(m * n), can be optimized to O(n)

---

#### Problem 8: Unique Paths

**Problem:** A robot is located at the top-left corner of an m x n grid. It can only move right or down. How many unique paths exist to reach the bottom-right corner?

**Approach:** dp[i][j] = number of paths to reach cell (i, j) = dp[i-1][j] + dp[i][j-1].

```javascript
function uniquePaths(m, n) {
  // Use 1D DP since each row only depends on the current and previous row
  const dp = Array(n).fill(1); // First row: all 1s (only way is to go right)

  for (let i = 1; i < m; i++) {
    for (let j = 1; j < n; j++) {
      dp[j] = dp[j] + dp[j - 1]; // dp[j] (from above) + dp[j-1] (from left)
    }
  }

  return dp[n - 1];
}
```

**Math approach (combination formula):**

```javascript
function uniquePathsMath(m, n) {
  // Answer is C(m+n-2, m-1) = (m+n-2)! / ((m-1)! * (n-1)!)
  let result = 1;
  for (let i = 1; i < m; i++) {
    result = result * (n - 1 + i) / i;
  }
  return Math.round(result);
}
```

**Time Complexity:** O(m * n) DP / O(min(m, n)) math
**Space Complexity:** O(n) DP / O(1) math

---

#### Problem 9: Word Break

**Problem:** Given a string s and a dictionary of words wordDict, return true if s can be segmented into a space-separated sequence of one or more dictionary words.

**Approach:** dp[i] = true if s[0..i-1] can be segmented. For each position i, check all possible last words ending at i.

```javascript
function wordBreak(s, wordDict) {
  const wordSet = new Set(wordDict);
  const n = s.length;
  // dp[i] = can s[0..i-1] be segmented?
  const dp = Array(n + 1).fill(false);
  dp[0] = true; // Empty string can be segmented

  for (let i = 1; i <= n; i++) {
    for (let j = 0; j < i; j++) {
      // If s[0..j-1] can be segmented AND s[j..i-1] is in the dictionary
      if (dp[j] && wordSet.has(s.slice(j, i))) {
        dp[i] = true;
        break;
      }
    }
  }

  return dp[n];
}
```

**Optimized with max word length check:**

```javascript
function wordBreakOptimized(s, wordDict) {
  const wordSet = new Set(wordDict);
  const maxLen = Math.max(...wordDict.map(w => w.length));
  const n = s.length;
  const dp = Array(n + 1).fill(false);
  dp[0] = true;

  for (let i = 1; i <= n; i++) {
    // Only check substrings up to the max word length
    for (let j = Math.max(0, i - maxLen); j < i; j++) {
      if (dp[j] && wordSet.has(s.slice(j, i))) {
        dp[i] = true;
        break;
      }
    }
  }

  return dp[n];
}
```

**Time Complexity:** O(n^2 * m) where m = average word length (for slice)
**Space Complexity:** O(n)

---

#### Problem 10: Decode Ways

**Problem:** A message encoded as digits ('1' = 'A', '2' = 'B', ..., '26' = 'Z'). Given a string s of digits, return the number of ways to decode it.

**Approach:** dp[i] = number of ways to decode s[0..i-1]. A single digit (1-9) adds dp[i-1] ways. A two-digit number (10-26) adds dp[i-2] ways.

```javascript
function numDecodings(s) {
  if (!s || s[0] === '0') return 0;
  const n = s.length;

  // dp[i] = ways to decode s[0..i-1]
  let prev2 = 1; // dp[0]: empty string = 1 way
  let prev1 = 1; // dp[1]: single non-zero digit = 1 way

  for (let i = 2; i <= n; i++) {
    let current = 0;

    // Single digit decode (s[i-1])
    const oneDigit = parseInt(s[i - 1]);
    if (oneDigit >= 1 && oneDigit <= 9) {
      current += prev1;
    }

    // Two digit decode (s[i-2..i-1])
    const twoDigit = parseInt(s.substring(i - 2, i));
    if (twoDigit >= 10 && twoDigit <= 26) {
      current += prev2;
    }

    prev2 = prev1;
    prev1 = current;
  }

  return prev1;
}
```

**Time Complexity:** O(n)
**Space Complexity:** O(1)

---

#### Problem 11: Maximum Product Subarray

**Problem:** Given an integer array nums, find the contiguous subarray with the largest product and return the product.

**Approach:** Track both the maximum and minimum product ending at each position (minimum matters because a negative times a negative becomes positive).

```javascript
function maxProduct(nums) {
  let maxProd = nums[0];
  let minProd = nums[0]; // Track min for negative * negative
  let result = nums[0];

  for (let i = 1; i < nums.length; i++) {
    const num = nums[i];

    // If num is negative, max and min swap roles
    if (num < 0) {
      [maxProd, minProd] = [minProd, maxProd];
    }

    // Either extend the subarray or start fresh
    maxProd = Math.max(num, maxProd * num);
    minProd = Math.min(num, minProd * num);

    result = Math.max(result, maxProd);
  }

  return result;
}
```

**Time Complexity:** O(n)
**Space Complexity:** O(1)

---

#### Problem 12: Palindrome Partitioning

**Problem:** Given a string s, partition s such that every substring of the partition is a palindrome. Return all possible palindrome partitionings.

**Approach:** Backtracking. At each position, try all possible palindrome substrings starting there. If it is a palindrome, add it to the current partition and recurse on the remainder.

```javascript
function partition(s) {
  const result = [];

  function isPalindrome(str, left, right) {
    while (left < right) {
      if (str[left] !== str[right]) return false;
      left++;
      right--;
    }
    return true;
  }

  function backtrack(start, current) {
    // If we have processed the entire string, we have a valid partition
    if (start === s.length) {
      result.push([...current]);
      return;
    }

    for (let end = start; end < s.length; end++) {
      // Only proceed if s[start..end] is a palindrome
      if (isPalindrome(s, start, end)) {
        current.push(s.substring(start, end + 1));
        backtrack(end + 1, current);
        current.pop(); // Backtrack
      }
    }
  }

  backtrack(0, []);
  return result;
}
```

**Optimized with DP palindrome precomputation:**

```javascript
function partitionOptimized(s) {
  const n = s.length;
  const result = [];

  // Precompute: isPalin[i][j] = true if s[i..j] is a palindrome
  const isPalin = Array.from({ length: n }, () => Array(n).fill(false));
  for (let i = n - 1; i >= 0; i--) {
    for (let j = i; j < n; j++) {
      if (s[i] === s[j] && (j - i <= 2 || isPalin[i + 1][j - 1])) {
        isPalin[i][j] = true;
      }
    }
  }

  function backtrack(start, current) {
    if (start === n) {
      result.push([...current]);
      return;
    }

    for (let end = start; end < n; end++) {
      if (isPalin[start][end]) {
        current.push(s.substring(start, end + 1));
        backtrack(end + 1, current);
        current.pop();
      }
    }
  }

  backtrack(0, []);
  return result;
}
```

**Time Complexity:** O(n * 2^n) - up to 2^n partitions, each takes O(n) to copy
**Space Complexity:** O(n^2) for palindrome table + O(n) recursion depth

---

## Part 3: Sorting & Searching

### Merge Sort

Divide-and-conquer: split the array in half, recursively sort each half, then merge them back together.

```javascript
function mergeSort(arr) {
  if (arr.length <= 1) return arr;

  const mid = Math.floor(arr.length / 2);
  const left = mergeSort(arr.slice(0, mid));
  const right = mergeSort(arr.slice(mid));

  return merge(left, right);
}

function merge(left, right) {
  const result = [];
  let i = 0, j = 0;

  while (i < left.length && j < right.length) {
    if (left[i] <= right[j]) {
      result.push(left[i++]);
    } else {
      result.push(right[j++]);
    }
  }

  // Append remaining elements
  while (i < left.length) result.push(left[i++]);
  while (j < right.length) result.push(right[j++]);

  return result;
}
```

**In-place merge sort (modifies original array):**

```javascript
function mergeSortInPlace(arr, left = 0, right = arr.length - 1) {
  if (left >= right) return;

  const mid = Math.floor((left + right) / 2);
  mergeSortInPlace(arr, left, mid);
  mergeSortInPlace(arr, mid + 1, right);
  mergeInPlace(arr, left, mid, right);
}

function mergeInPlace(arr, left, mid, right) {
  const temp = [];
  let i = left, j = mid + 1;

  while (i <= mid && j <= right) {
    if (arr[i] <= arr[j]) temp.push(arr[i++]);
    else temp.push(arr[j++]);
  }
  while (i <= mid) temp.push(arr[i++]);
  while (j <= right) temp.push(arr[j++]);

  for (let k = 0; k < temp.length; k++) {
    arr[left + k] = temp[k];
  }
}
```

**Time Complexity:** O(n log n) always
**Space Complexity:** O(n)
**Stable:** Yes

---

### Quick Sort

Pick a pivot, partition the array so elements less than pivot are on the left and greater are on the right, then recursively sort the partitions.

```javascript
function quickSort(arr, left = 0, right = arr.length - 1) {
  if (left >= right) return arr;

  const pivotIndex = partitionArray(arr, left, right);
  quickSort(arr, left, pivotIndex - 1);
  quickSort(arr, pivotIndex + 1, right);

  return arr;
}

function partitionArray(arr, left, right) {
  // Use the rightmost element as pivot
  const pivot = arr[right];
  let i = left; // Pointer for the next position of smaller element

  for (let j = left; j < right; j++) {
    if (arr[j] < pivot) {
      [arr[i], arr[j]] = [arr[j], arr[i]];
      i++;
    }
  }

  // Place pivot in its correct position
  [arr[i], arr[right]] = [arr[right], arr[i]];
  return i;
}
```

**Randomized pivot (avoids worst case on sorted input):**

```javascript
function quickSortRandomized(arr, left = 0, right = arr.length - 1) {
  if (left >= right) return arr;

  // Randomly select pivot and swap with rightmost
  const randomIdx = left + Math.floor(Math.random() * (right - left + 1));
  [arr[randomIdx], arr[right]] = [arr[right], arr[randomIdx]];

  const pivotIndex = partitionArray(arr, left, right);
  quickSortRandomized(arr, left, pivotIndex - 1);
  quickSortRandomized(arr, pivotIndex + 1, right);

  return arr;
}
```

**Time Complexity:** O(n log n) average, O(n^2) worst case
**Space Complexity:** O(log n) average for recursion stack
**Stable:** No

| Sort | Best | Average | Worst | Space | Stable |
|---|---|---|---|---|---|
| Merge Sort | O(n log n) | O(n log n) | O(n log n) | O(n) | Yes |
| Quick Sort | O(n log n) | O(n log n) | O(n^2) | O(log n) | No |

---

### Binary Search Variations

#### Standard Binary Search

```javascript
function binarySearch(arr, target) {
  let lo = 0, hi = arr.length - 1;

  while (lo <= hi) {
    const mid = lo + Math.floor((hi - lo) / 2); // Avoids overflow
    if (arr[mid] === target) return mid;
    if (arr[mid] < target) lo = mid + 1;
    else hi = mid - 1;
  }

  return -1; // Not found
}
```

#### Find First Occurrence (Left Boundary)

```javascript
function findFirst(arr, target) {
  let lo = 0, hi = arr.length - 1;
  let result = -1;

  while (lo <= hi) {
    const mid = lo + Math.floor((hi - lo) / 2);
    if (arr[mid] === target) {
      result = mid;    // Record this position
      hi = mid - 1;    // Keep searching left
    } else if (arr[mid] < target) {
      lo = mid + 1;
    } else {
      hi = mid - 1;
    }
  }

  return result;
}
```

#### Find Last Occurrence (Right Boundary)

```javascript
function findLast(arr, target) {
  let lo = 0, hi = arr.length - 1;
  let result = -1;

  while (lo <= hi) {
    const mid = lo + Math.floor((hi - lo) / 2);
    if (arr[mid] === target) {
      result = mid;    // Record this position
      lo = mid + 1;    // Keep searching right
    } else if (arr[mid] < target) {
      lo = mid + 1;
    } else {
      hi = mid - 1;
    }
  }

  return result;
}
```

#### Find Insertion Position (Lower Bound)

```javascript
function lowerBound(arr, target) {
  let lo = 0, hi = arr.length;

  while (lo < hi) {
    const mid = lo + Math.floor((hi - lo) / 2);
    if (arr[mid] < target) lo = mid + 1;
    else hi = mid;
  }

  return lo; // First position where arr[lo] >= target
}
```

---

### Sorting & Searching Problems

---

#### Problem 1: Search in Rotated Sorted Array

**Problem:** Given a sorted array that has been rotated at some pivot, and a target value, return the index of the target or -1 if not found. All values are unique.

**Approach:** Modified binary search. At each step, determine which half is sorted. If the target lies within the sorted half, search there; otherwise search the other half.

```javascript
function search(nums, target) {
  let lo = 0, hi = nums.length - 1;

  while (lo <= hi) {
    const mid = lo + Math.floor((hi - lo) / 2);

    if (nums[mid] === target) return mid;

    // Determine which half is sorted
    if (nums[lo] <= nums[mid]) {
      // Left half is sorted
      if (target >= nums[lo] && target < nums[mid]) {
        hi = mid - 1; // Target is in the sorted left half
      } else {
        lo = mid + 1; // Target is in the right half
      }
    } else {
      // Right half is sorted
      if (target > nums[mid] && target <= nums[hi]) {
        lo = mid + 1; // Target is in the sorted right half
      } else {
        hi = mid - 1; // Target is in the left half
      }
    }
  }

  return -1;
}
```

**Time Complexity:** O(log n)
**Space Complexity:** O(1)

---

#### Problem 2: Find First and Last Position of Element in Sorted Array

**Problem:** Given a sorted array of integers and a target value, find the starting and ending position of the target. Return [-1, -1] if not found.

**Approach:** Two binary searches: one to find the leftmost occurrence, one to find the rightmost.

```javascript
function searchRange(nums, target) {
  return [findBound(nums, target, true), findBound(nums, target, false)];
}

function findBound(nums, target, isFirst) {
  let lo = 0, hi = nums.length - 1;
  let result = -1;

  while (lo <= hi) {
    const mid = lo + Math.floor((hi - lo) / 2);

    if (nums[mid] === target) {
      result = mid;
      if (isFirst) {
        hi = mid - 1; // Search left for first occurrence
      } else {
        lo = mid + 1; // Search right for last occurrence
      }
    } else if (nums[mid] < target) {
      lo = mid + 1;
    } else {
      hi = mid - 1;
    }
  }

  return result;
}
```

**Time Complexity:** O(log n)
**Space Complexity:** O(1)

---

#### Problem 3: Median of Two Sorted Arrays

**Problem:** Given two sorted arrays nums1 and nums2, return the median of the two sorted arrays. The overall run time complexity should be O(log(m+n)).

**Approach:** Binary search on the shorter array. Partition both arrays such that all elements on the left side are less than or equal to all elements on the right side.

```javascript
function findMedianSortedArrays(nums1, nums2) {
  // Ensure nums1 is the shorter array
  if (nums1.length > nums2.length) {
    [nums1, nums2] = [nums2, nums1];
  }

  const m = nums1.length, n = nums2.length;
  const halfLen = Math.floor((m + n + 1) / 2);
  let lo = 0, hi = m;

  while (lo <= hi) {
    const i = Math.floor((lo + hi) / 2); // Partition point in nums1
    const j = halfLen - i;                // Partition point in nums2

    // Elements at the partition boundaries
    const nums1Left = i === 0 ? -Infinity : nums1[i - 1];
    const nums1Right = i === m ? Infinity : nums1[i];
    const nums2Left = j === 0 ? -Infinity : nums2[j - 1];
    const nums2Right = j === n ? Infinity : nums2[j];

    if (nums1Left <= nums2Right && nums2Left <= nums1Right) {
      // Found the correct partition
      if ((m + n) % 2 === 1) {
        return Math.max(nums1Left, nums2Left); // Odd total: median is max of left
      }
      return (Math.max(nums1Left, nums2Left) + Math.min(nums1Right, nums2Right)) / 2;
    } else if (nums1Left > nums2Right) {
      hi = i - 1; // Move partition left in nums1
    } else {
      lo = i + 1; // Move partition right in nums1
    }
  }

  return 0; // Should not reach here with valid input
}
```

**Time Complexity:** O(log(min(m, n)))
**Space Complexity:** O(1)

---

#### Problem 4: Kth Largest Element in an Array

**Problem:** Given an integer array nums and an integer k, return the kth largest element.

**Approach 1 - Quickselect:** Partition around a pivot. If the pivot lands at index n-k, we found it. Otherwise, recurse into the relevant half.

```javascript
function findKthLargest(nums, k) {
  const targetIndex = nums.length - k; // kth largest = (n-k)th smallest
  return quickSelect(nums, 0, nums.length - 1, targetIndex);
}

function quickSelect(nums, left, right, targetIndex) {
  if (left === right) return nums[left];

  // Random pivot for better average performance
  const randomIdx = left + Math.floor(Math.random() * (right - left + 1));
  [nums[randomIdx], nums[right]] = [nums[right], nums[randomIdx]];

  const pivot = nums[right];
  let i = left;

  for (let j = left; j < right; j++) {
    if (nums[j] < pivot) {
      [nums[i], nums[j]] = [nums[j], nums[i]];
      i++;
    }
  }

  [nums[i], nums[right]] = [nums[right], nums[i]];

  // Pivot is now at index i
  if (i === targetIndex) return nums[i];
  if (i < targetIndex) return quickSelect(nums, i + 1, right, targetIndex);
  return quickSelect(nums, left, i - 1, targetIndex);
}
```

**Approach 2 - Min Heap of size k:**

```javascript
function findKthLargestHeap(nums, k) {
  // Use a min-heap of size k
  // After processing all elements, the heap top is the kth largest
  const heap = new MinHeap();

  for (const num of nums) {
    heap.push([num]);
    if (heap.size > k) heap.pop();
  }

  return heap.pop()[0];
}
```

**Time Complexity:** O(n) average for Quickselect, O(n log k) for heap
**Space Complexity:** O(1) Quickselect (in-place), O(k) heap

---

#### Problem 5: Merge k Sorted Lists

**Problem:** Given an array of k linked-lists, each sorted in ascending order, merge all the linked-lists into one sorted linked-list and return it.

**Approach 1 - Divide and Conquer:** Pair up lists and merge them, halving the number of lists each round. Like merge sort on lists.

```javascript
class ListNode {
  constructor(val = 0, next = null) {
    this.val = val;
    this.next = next;
  }
}

function mergeKLists(lists) {
  if (!lists || lists.length === 0) return null;

  while (lists.length > 1) {
    const merged = [];
    for (let i = 0; i < lists.length; i += 2) {
      const l1 = lists[i];
      const l2 = i + 1 < lists.length ? lists[i + 1] : null;
      merged.push(mergeTwoLists(l1, l2));
    }
    lists = merged;
  }

  return lists[0];
}

function mergeTwoLists(l1, l2) {
  const dummy = new ListNode(0);
  let current = dummy;

  while (l1 && l2) {
    if (l1.val <= l2.val) {
      current.next = l1;
      l1 = l1.next;
    } else {
      current.next = l2;
      l2 = l2.next;
    }
    current = current.next;
  }

  current.next = l1 || l2;
  return dummy.next;
}
```

**Approach 2 - Min Heap:**

```javascript
function mergeKListsHeap(lists) {
  const heap = new MinHeap();
  const dummy = new ListNode(0);
  let current = dummy;

  // Add the head of each non-empty list to the heap
  for (let i = 0; i < lists.length; i++) {
    if (lists[i]) {
      heap.push([lists[i].val, i, lists[i]]);
    }
  }

  while (heap.size > 0) {
    const [val, idx, node] = heap.pop();
    current.next = node;
    current = current.next;

    if (node.next) {
      heap.push([node.next.val, idx, node.next]);
    }
  }

  return dummy.next;
}
```

**Time Complexity:** O(N log k) where N = total elements, k = number of lists
**Space Complexity:** O(k) for heap / O(1) for divide and conquer (excluding recursion)

---

## Quick Reference: Algorithm Selection Guide

| Problem Pattern | Algorithm | Time |
|---|---|---|
| Find all combinations/subsets | Backtracking | O(2^n) |
| Find all permutations | Backtracking | O(n!) |
| Constraint satisfaction (Sudoku, N-Queens) | Backtracking with pruning | Varies |
| Optimal value with overlapping subproblems | Dynamic Programming | Varies |
| Count ways / min cost on a sequence | 1D DP | O(n) to O(n^2) |
| Compare two sequences | 2D DP (LCS pattern) | O(m * n) |
| Include/exclude items with capacity | Knapsack DP | O(n * W) |
| Find element in sorted array | Binary Search | O(log n) |
| Find kth element | Quickselect | O(n) average |
| Sort with stability needed | Merge Sort | O(n log n) |
| Sort in-place | Quick Sort | O(n log n) avg |
| Merge k sorted sequences | Heap or Divide & Conquer | O(N log k) |

---

## Key Interview Tips

1. **Recursion:** Always define the base case first. Draw the recursion tree for small inputs to verify correctness.
2. **Backtracking:** If the problem says "find all" or "generate all," backtracking is likely the approach. Prune early to improve performance.
3. **DP identification:** If a problem has overlapping subproblems and optimal substructure, it is a DP problem. Look for phrases like "minimum cost," "number of ways," "maximum profit."
4. **Top-down vs bottom-up:** Start with memoization (easier to write), then convert to tabulation if the interviewer asks for optimization.
5. **Space optimization in DP:** Many 2D DP problems only depend on the previous row, so you can reduce space from O(m * n) to O(n). For 1D problems, often just two variables suffice.
6. **Binary search:** Applicable whenever the search space is monotonic (sorted array, or a function that is monotonically increasing/decreasing). Consider binary search on the answer for optimization problems.
7. **Quickselect vs sorting:** If you only need the kth element (not the full sorted order), Quickselect gives O(n) average compared to O(n log n) for sorting.
