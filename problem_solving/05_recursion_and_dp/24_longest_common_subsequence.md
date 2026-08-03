# Lesson 24: Longest Common Subsequence

## Problem Statement

Given two strings `text1` and `text2`, return the length of their **longest common subsequence** (LCS). If there is no common subsequence, return `0`.

A **subsequence** is a sequence that can be derived from a string by deleting some (or no) characters without changing the relative order of the remaining characters.

For example, "ace" is a subsequence of "abcde" (delete b, d), but "aec" is not.

### Examples

```
Input: text1 = "abcde", text2 = "ace"
Output: 3
Explanation: LCS is "ace", length 3

Input: text1 = "abc", text2 = "abc"
Output: 3
Explanation: LCS is "abc" (entire string)

Input: text1 = "abc", text2 = "def"
Output: 0
Explanation: No common subsequence

Input: text1 = "AGGTAB", text2 = "GXTXAYB"
Output: 4
Explanation: LCS is "GTAB"
```

**Constraints:**
- 1 <= text1.length, text2.length <= 1000
- text1 and text2 consist of lowercase (or uppercase) English letters

---

## Step-by-Step Approach

### Defining the Subproblem

Let `dp[i][j]` = length of the LCS of `text1[0..i-1]` and `text2[0..j-1]`.

We use 1-based indexing for dp to simplify boundary handling (row 0 and column 0 represent empty strings).

### The State Transition

Compare characters at position i and j:

```
If text1[i-1] == text2[j-1]:
    dp[i][j] = dp[i-1][j-1] + 1       // characters match, extend LCS
Else:
    dp[i][j] = max(dp[i-1][j], dp[i][j-1])  // skip one character from either string
```

**Intuition:**
- If the characters match, they are part of the LCS. Add 1 to the LCS of the remaining prefixes.
- If they do not match, the LCS is the better of: (a) dropping the last char of text1, or (b) dropping the last char of text2.

**Base case:** `dp[0][j] = 0` and `dp[i][0] = 0` (empty string has LCS of 0 with anything).

### Approach 1: Naive Recursion

For each pair of indices, either the characters match (advance both) or they do not (try advancing each one separately, take the max).

- Time: O(2^(m+n)) in the worst case
- Space: O(m+n) recursion depth

### Approach 2: Memoization (Top-Down DP)

Cache results for each (i, j) pair.

- Time: O(m * n)
- Space: O(m * n)

### Approach 3: Tabulation (Bottom-Up DP)

Fill a 2D table of size (m+1) x (n+1).

- Time: O(m * n)
- Space: O(m * n)

### Approach 4: Space-Optimized

Since each row only depends on the previous row, use two 1D arrays.

- Time: O(m * n)
- Space: O(min(m, n))

---

## Solution in JavaScript

```javascript
// Approach 1: Naive Recursion -- O(2^(m+n)) time
function lcsNaive(text1, text2, i = text1.length, j = text2.length) {
    if (i === 0 || j === 0) return 0;
    if (text1[i - 1] === text2[j - 1]) {
        return 1 + lcsNaive(text1, text2, i - 1, j - 1);
    }
    return Math.max(
        lcsNaive(text1, text2, i - 1, j),
        lcsNaive(text1, text2, i, j - 1)
    );
}

// Approach 2: Memoization -- O(m*n) time, O(m*n) space
function lcsMemo(text1, text2) {
    const memo = {};
    function helper(i, j) {
        if (i === 0 || j === 0) return 0;
        const key = `${i},${j}`;
        if (key in memo) return memo[key];
        if (text1[i - 1] === text2[j - 1]) {
            memo[key] = 1 + helper(i - 1, j - 1);
        } else {
            memo[key] = Math.max(helper(i - 1, j), helper(i, j - 1));
        }
        return memo[key];
    }
    return helper(text1.length, text2.length);
}

// Approach 3: Tabulation -- O(m*n) time, O(m*n) space
function longestCommonSubsequence(text1, text2) {
    const m = text1.length;
    const n = text2.length;
    const dp = Array.from({ length: m + 1 }, () => new Array(n + 1).fill(0));

    for (let i = 1; i <= m; i++) {
        for (let j = 1; j <= n; j++) {
            if (text1[i - 1] === text2[j - 1]) {
                dp[i][j] = dp[i - 1][j - 1] + 1;
            } else {
                dp[i][j] = Math.max(dp[i - 1][j], dp[i][j - 1]);
            }
        }
    }

    return dp[m][n];
}

// Approach 4: Space-Optimized -- O(m*n) time, O(min(m,n)) space
function lcsOptimized(text1, text2) {
    // Ensure text2 is the shorter string for space optimization
    if (text1.length < text2.length) [text1, text2] = [text2, text1];
    const n = text2.length;
    let prev = new Array(n + 1).fill(0);
    let curr = new Array(n + 1).fill(0);

    for (let i = 1; i <= text1.length; i++) {
        for (let j = 1; j <= n; j++) {
            if (text1[i - 1] === text2[j - 1]) {
                curr[j] = prev[j - 1] + 1;
            } else {
                curr[j] = Math.max(prev[j], curr[j - 1]);
            }
        }
        [prev, curr] = [curr, prev];
        curr.fill(0);
    }

    return prev[n];
}
```

---

## Solution in Python

```python
# Approach 1: Naive Recursion -- O(2^(m+n)) time
def lcs_naive(text1: str, text2: str) -> int:
    def helper(i: int, j: int) -> int:
        if i == 0 or j == 0:
            return 0
        if text1[i - 1] == text2[j - 1]:
            return 1 + helper(i - 1, j - 1)
        return max(helper(i - 1, j), helper(i, j - 1))

    return helper(len(text1), len(text2))

# Approach 2: Memoization -- O(m*n) time, O(m*n) space
def lcs_memo(text1: str, text2: str) -> int:
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def helper(i: int, j: int) -> int:
        if i == 0 or j == 0:
            return 0
        if text1[i - 1] == text2[j - 1]:
            return 1 + helper(i - 1, j - 1)
        return max(helper(i - 1, j), helper(i, j - 1))

    return helper(len(text1), len(text2))

# Approach 3: Tabulation -- O(m*n) time, O(m*n) space
def longest_common_subsequence(text1: str, text2: str) -> int:
    m, n = len(text1), len(text2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if text1[i - 1] == text2[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])

    return dp[m][n]

# Approach 4: Space-Optimized -- O(m*n) time, O(min(m,n)) space
def lcs_optimized(text1: str, text2: str) -> int:
    if len(text1) < len(text2):
        text1, text2 = text2, text1
    n = len(text2)
    prev = [0] * (n + 1)
    curr = [0] * (n + 1)

    for i in range(1, len(text1) + 1):
        for j in range(1, n + 1):
            if text1[i - 1] == text2[j - 1]:
                curr[j] = prev[j - 1] + 1
            else:
                curr[j] = max(prev[j], curr[j - 1])
        prev, curr = curr, [0] * (n + 1)

    return prev[n]
```

---

## Walkthrough Example

**Input:** text1 = "abcde", text2 = "ace"

### Trace: Building the 2D DP Table

```
     ""  a  c  e
  ""  0  0  0  0
  a   0  ?  ?  ?
  b   0  ?  ?  ?
  c   0  ?  ?  ?
  d   0  ?  ?  ?
  e   0  ?  ?  ?
```

**Filling row by row:**

```
i=1 (a), j=1 (a): a==a -> dp[1][1] = dp[0][0]+1 = 1
i=1 (a), j=2 (c): a!=c -> dp[1][2] = max(dp[0][2], dp[1][1]) = max(0,1) = 1
i=1 (a), j=3 (e): a!=e -> dp[1][3] = max(dp[0][3], dp[1][2]) = max(0,1) = 1

i=2 (b), j=1 (a): b!=a -> dp[2][1] = max(dp[1][1], dp[2][0]) = max(1,0) = 1
i=2 (b), j=2 (c): b!=c -> dp[2][2] = max(dp[1][2], dp[2][1]) = max(1,1) = 1
i=2 (b), j=3 (e): b!=e -> dp[2][3] = max(dp[1][3], dp[2][2]) = max(1,1) = 1

i=3 (c), j=1 (a): c!=a -> dp[3][1] = max(dp[2][1], dp[3][0]) = max(1,0) = 1
i=3 (c), j=2 (c): c==c -> dp[3][2] = dp[2][1]+1 = 1+1 = 2
i=3 (c), j=3 (e): c!=e -> dp[3][3] = max(dp[2][3], dp[3][2]) = max(1,2) = 2

i=4 (d), j=1 (a): d!=a -> dp[4][1] = max(dp[3][1], dp[4][0]) = 1
i=4 (d), j=2 (c): d!=c -> dp[4][2] = max(dp[3][2], dp[4][1]) = max(2,1) = 2
i=4 (d), j=3 (e): d!=e -> dp[4][3] = max(dp[3][3], dp[4][2]) = max(2,2) = 2

i=5 (e), j=1 (a): e!=a -> dp[5][1] = max(dp[4][1], dp[5][0]) = 1
i=5 (e), j=2 (c): e!=c -> dp[5][2] = max(dp[4][2], dp[5][1]) = max(2,1) = 2
i=5 (e), j=3 (e): e==e -> dp[5][3] = dp[4][2]+1 = 2+1 = 3
```

**Final table:**

```
     ""  a  c  e
  ""  0  0  0  0
  a   0  1  1  1
  b   0  1  1  1
  c   0  1  2  2
  d   0  1  2  2
  e   0  1  2  3
```

**Answer: dp[5][3] = 3** (the LCS is "ace")

---

## Complexity Analysis

| Approach | Time | Space | Notes |
|---|---|---|---|
| Naive Recursion | O(2^(m+n)) | O(m+n) | Exponential branching |
| Memoization | O(m * n) | O(m * n) | m*n unique subproblems |
| Tabulation | O(m * n) | O(m * n) | 2D table |
| Space-Optimized | O(m * n) | O(min(m,n)) | Two rows instead of full table |

Where m = len(text1), n = len(text2).

---

## Key Takeaways

1. **Two-string DP problems typically use a 2D table.** Whenever you compare two sequences, think `dp[i][j]` where i and j are indices into the two sequences.

2. **The match/no-match split** is the fundamental pattern: if characters match, take the diagonal + 1. If not, take the max of left or top. Draw the table -- it makes the logic visual.

3. **1-based indexing in dp** simplifies boundary conditions. Row 0 and column 0 represent empty prefixes and are naturally 0.

4. **Recovering the actual LCS** (not just its length): backtrack through the dp table. Start at dp[m][n]. If characters match, include it and move diagonally. Otherwise, move toward the larger neighbor.

5. **Related problems:** Longest Common Substring (requires contiguous characters -- reset to 0 on mismatch instead of taking max), Edit Distance (adds insert/delete/replace operations), Shortest Common Supersequence.

6. **Space optimization works** because each cell depends only on the current row and the row above. This is a common pattern in 2D DP -- always check if you can reduce to 1D.
