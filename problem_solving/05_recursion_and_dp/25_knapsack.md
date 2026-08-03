# Lesson 25: 0/1 Knapsack Problem

## Problem Statement

You are given `n` items, each with a **weight** and a **value**, and a knapsack with a maximum weight **capacity** `W`. Each item can either be **included or excluded** (0/1 -- no fractions). Find the **maximum total value** that fits within the capacity.

### Examples

```
Input: weights = [1, 3, 4, 5], values = [1, 4, 5, 7], W = 7
Output: 9
Explanation: Take items with weight 3 (value 4) and weight 4 (value 5). Total weight = 7, value = 9.

Input: weights = [2, 3, 4, 5], values = [3, 4, 5, 6], W = 5
Output: 7
Explanation: Take items with weight 2 (value 3) and weight 3 (value 4). Total weight = 5, value = 7.

Input: weights = [1, 2, 3], values = [6, 10, 12], W = 5
Output: 22
Explanation: Take items with weight 2 (value 10) and weight 3 (value 12). Total weight = 5, value = 22.

Input: weights = [10], values = [100], W = 5
Output: 0
Explanation: The single item is too heavy. Cannot take anything.
```

**Constraints:**
- 1 <= n <= 1000
- 1 <= W <= 1000
- 1 <= weights[i], values[i] <= 1000

---

## Step-by-Step Approach

### Defining the Subproblem

Let `dp[i][w]` = maximum value achievable using the first `i` items with knapsack capacity `w`.

**Goal:** Find `dp[n][W]`.

### The State Transition

For each item `i` with weight `wt[i-1]` and value `val[i-1]`, we have two choices:

1. **Skip item i:** `dp[i][w] = dp[i-1][w]`
2. **Take item i** (only if `wt[i-1] <= w`): `dp[i][w] = dp[i-1][w - wt[i-1]] + val[i-1]`

```
dp[i][w] = max(
    dp[i-1][w],                              // skip item i
    dp[i-1][w - wt[i-1]] + val[i-1]          // take item i (if it fits)
)
```

**Note:** We use `dp[i-1]` (not `dp[i]`) when taking an item because each item can only be used once (0/1 property).

**Base case:** `dp[0][w] = 0` for all w (no items = no value), and `dp[i][0] = 0` for all i (no capacity = no value).

### Approach 1: Naive Recursion

For each item, try including or excluding it. Take the maximum.

- Time: O(2^n) -- two choices per item
- Space: O(n) recursion depth

### Approach 2: Memoization (Top-Down DP)

Cache results for each (item_index, remaining_capacity) pair.

- Time: O(n * W)
- Space: O(n * W)

### Approach 3: Tabulation (Bottom-Up 2D DP)

Fill a table of size (n+1) x (W+1).

- Time: O(n * W)
- Space: O(n * W)

### Approach 4: Space-Optimized (1D DP)

Since row `i` only depends on row `i-1`, we can use a single 1D array. The trick: **iterate capacity from right to left** to avoid using an already-updated value.

- Time: O(n * W)
- Space: O(W)

---

## Solution in JavaScript

```javascript
// Approach 1: Naive Recursion -- O(2^n) time
function knapsackNaive(weights, values, W, i = weights.length) {
    if (i === 0 || W === 0) return 0;

    // If current item is too heavy, skip it
    if (weights[i - 1] > W) {
        return knapsackNaive(weights, values, W, i - 1);
    }

    // Max of skipping or taking the item
    return Math.max(
        knapsackNaive(weights, values, W, i - 1),
        values[i - 1] + knapsackNaive(weights, values, W - weights[i - 1], i - 1)
    );
}

// Approach 2: Memoization -- O(n*W) time, O(n*W) space
function knapsackMemo(weights, values, W) {
    const memo = {};
    function helper(i, w) {
        if (i === 0 || w === 0) return 0;
        const key = `${i},${w}`;
        if (key in memo) return memo[key];

        if (weights[i - 1] > w) {
            memo[key] = helper(i - 1, w);
        } else {
            memo[key] = Math.max(
                helper(i - 1, w),
                values[i - 1] + helper(i - 1, w - weights[i - 1])
            );
        }
        return memo[key];
    }
    return helper(weights.length, W);
}

// Approach 3: Tabulation (2D) -- O(n*W) time, O(n*W) space
function knapsack2D(weights, values, W) {
    const n = weights.length;
    const dp = Array.from({ length: n + 1 }, () => new Array(W + 1).fill(0));

    for (let i = 1; i <= n; i++) {
        for (let w = 1; w <= W; w++) {
            dp[i][w] = dp[i - 1][w]; // skip item i
            if (weights[i - 1] <= w) {
                dp[i][w] = Math.max(
                    dp[i][w],
                    dp[i - 1][w - weights[i - 1]] + values[i - 1]
                );
            }
        }
    }

    return dp[n][W];
}

// Approach 4: Space-Optimized (1D) -- O(n*W) time, O(W) space
function knapsack(weights, values, W) {
    const n = weights.length;
    const dp = new Array(W + 1).fill(0);

    for (let i = 0; i < n; i++) {
        // IMPORTANT: iterate w from RIGHT to LEFT
        for (let w = W; w >= weights[i]; w--) {
            dp[w] = Math.max(dp[w], dp[w - weights[i]] + values[i]);
        }
    }

    return dp[W];
}
```

---

## Solution in Python

```python
from typing import List

# Approach 1: Naive Recursion -- O(2^n) time
def knapsack_naive(weights: List[int], values: List[int], W: int) -> int:
    def helper(i: int, w: int) -> int:
        if i == 0 or w == 0:
            return 0
        if weights[i - 1] > w:
            return helper(i - 1, w)
        return max(
            helper(i - 1, w),
            values[i - 1] + helper(i - 1, w - weights[i - 1])
        )

    return helper(len(weights), W)

# Approach 2: Memoization -- O(n*W) time, O(n*W) space
def knapsack_memo(weights: List[int], values: List[int], W: int) -> int:
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def helper(i: int, w: int) -> int:
        if i == 0 or w == 0:
            return 0
        if weights[i - 1] > w:
            return helper(i - 1, w)
        return max(
            helper(i - 1, w),
            values[i - 1] + helper(i - 1, w - weights[i - 1])
        )

    return helper(len(weights), W)

# Approach 3: Tabulation (2D) -- O(n*W) time, O(n*W) space
def knapsack_2d(weights: List[int], values: List[int], W: int) -> int:
    n = len(weights)
    dp = [[0] * (W + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        for w in range(1, W + 1):
            dp[i][w] = dp[i - 1][w]  # skip item i
            if weights[i - 1] <= w:
                dp[i][w] = max(
                    dp[i][w],
                    dp[i - 1][w - weights[i - 1]] + values[i - 1]
                )

    return dp[n][W]

# Approach 4: Space-Optimized (1D) -- O(n*W) time, O(W) space
def knapsack(weights: List[int], values: List[int], W: int) -> int:
    n = len(weights)
    dp = [0] * (W + 1)

    for i in range(n):
        # IMPORTANT: iterate w from RIGHT to LEFT
        for w in range(W, weights[i] - 1, -1):
            dp[w] = max(dp[w], dp[w - weights[i]] + values[i])

    return dp[W]
```

---

## Walkthrough Example

**Input:** weights = [1, 3, 4, 5], values = [1, 4, 5, 7], W = 7

### Trace: 2D Tabulation

Items (1-indexed):
- Item 1: weight=1, value=1
- Item 2: weight=3, value=4
- Item 3: weight=4, value=5
- Item 4: weight=5, value=7

```
Initial dp table (all zeros):

        w=0  w=1  w=2  w=3  w=4  w=5  w=6  w=7
i=0      0    0    0    0    0    0    0    0
i=1      0    ?    ?    ?    ?    ?    ?    ?
i=2      0    ?    ?    ?    ?    ?    ?    ?
i=3      0    ?    ?    ?    ?    ?    ?    ?
i=4      0    ?    ?    ?    ?    ?    ?    ?
```

**Row i=1 (item: wt=1, val=1):**

```
w=1: max(dp[0][1], dp[0][0]+1) = max(0, 1) = 1
w=2: max(dp[0][2], dp[0][1]+1) = max(0, 1) = 1
w=3 to w=7: all 1 (can only take item 1)

        w=0  w=1  w=2  w=3  w=4  w=5  w=6  w=7
i=1      0    1    1    1    1    1    1    1
```

**Row i=2 (item: wt=3, val=4):**

```
w=1: 3>1, skip -> dp[1][1] = 1
w=2: 3>2, skip -> dp[1][2] = 1
w=3: max(dp[1][3], dp[1][0]+4) = max(1, 4) = 4
w=4: max(dp[1][4], dp[1][1]+4) = max(1, 5) = 5   (items 1+2)
w=5: max(dp[1][5], dp[1][2]+4) = max(1, 5) = 5
w=6: max(dp[1][6], dp[1][3]+4) = max(1, 5) = 5
w=7: max(dp[1][7], dp[1][4]+4) = max(1, 5) = 5

        w=0  w=1  w=2  w=3  w=4  w=5  w=6  w=7
i=2      0    1    1    4    5    5    5    5
```

**Row i=3 (item: wt=4, val=5):**

```
w=1: skip -> 1
w=2: skip -> 1
w=3: skip -> 4
w=4: max(dp[2][4], dp[2][0]+5) = max(5, 5) = 5
w=5: max(dp[2][5], dp[2][1]+5) = max(5, 6) = 6   (items 1+3)
w=6: max(dp[2][6], dp[2][2]+5) = max(5, 6) = 6
w=7: max(dp[2][7], dp[2][3]+5) = max(5, 9) = 9   (items 2+3)

        w=0  w=1  w=2  w=3  w=4  w=5  w=6  w=7
i=3      0    1    1    4    5    6    6    9
```

**Row i=4 (item: wt=5, val=7):**

```
w=1 to w=4: skip -> same as row 3
w=5: max(dp[3][5], dp[3][0]+7) = max(6, 7) = 7
w=6: max(dp[3][6], dp[3][1]+7) = max(6, 8) = 8   (items 1+4)
w=7: max(dp[3][7], dp[3][2]+7) = max(9, 8) = 9   (items 2+3 still best!)

        w=0  w=1  w=2  w=3  w=4  w=5  w=6  w=7
i=4      0    1    1    4    5    7    8    9
```

**Answer: dp[4][7] = 9** (items 2 and 3: weight 3+4=7, value 4+5=9)

### Trace: 1D Space-Optimized

```
Initial: dp = [0, 0, 0, 0, 0, 0, 0, 0]
               w=0 w=1 w=2 w=3 w=4 w=5 w=6 w=7

Item 0 (wt=1, val=1): iterate w from 7 down to 1
  w=7: max(dp[7], dp[6]+1) = max(0,1) = 1
  w=6: max(0, 0+1) = 1
  ...all become 1
  dp = [0, 1, 1, 1, 1, 1, 1, 1]

Item 1 (wt=3, val=4): iterate w from 7 down to 3
  w=7: max(dp[7], dp[4]+4) = max(1, 5) = 5
  w=6: max(dp[6], dp[3]+4) = max(1, 5) = 5
  w=5: max(dp[5], dp[2]+4) = max(1, 5) = 5
  w=4: max(dp[4], dp[1]+4) = max(1, 5) = 5
  w=3: max(dp[3], dp[0]+4) = max(1, 4) = 4
  dp = [0, 1, 1, 4, 5, 5, 5, 5]

Item 2 (wt=4, val=5): iterate w from 7 down to 4
  w=7: max(dp[7], dp[3]+5) = max(5, 9) = 9
  w=6: max(dp[6], dp[2]+5) = max(5, 6) = 6
  w=5: max(dp[5], dp[1]+5) = max(5, 6) = 6
  w=4: max(dp[4], dp[0]+5) = max(5, 5) = 5
  dp = [0, 1, 1, 4, 5, 6, 6, 9]

Item 3 (wt=5, val=7): iterate w from 7 down to 5
  w=7: max(dp[7], dp[2]+7) = max(9, 8) = 9
  w=6: max(dp[6], dp[1]+7) = max(6, 8) = 8
  w=5: max(dp[5], dp[0]+7) = max(6, 7) = 7
  dp = [0, 1, 1, 4, 5, 7, 8, 9]

Answer: dp[7] = 9
```

**Why right-to-left?** If we went left-to-right, updating dp[3]=4 first would mean dp[6] reads the updated dp[3] (which already includes item 1), effectively using item 1 twice. Right-to-left ensures we read values from the "previous row."

---

## Complexity Analysis

| Approach | Time | Space | Notes |
|---|---|---|---|
| Naive Recursion | O(2^n) | O(n) | Two choices per item |
| Memoization | O(n * W) | O(n * W) | n*W unique states |
| 2D Tabulation | O(n * W) | O(n * W) | Full table |
| 1D Space-Optimized | O(n * W) | O(W) | Single array, right-to-left iteration |

Where n = number of items, W = knapsack capacity. Note this is **pseudo-polynomial** -- polynomial in the numeric value of W, not in the number of bits needed to represent W.

---

## Key Takeaways

1. **0/1 means each item is used at most once.** This is why we reference `dp[i-1]` (the row without this item) when deciding to take it. Compare with unbounded knapsack (Coin Change) where you reference `dp[i]` (same row, can reuse).

2. **The right-to-left trick** in the 1D optimization is essential and frequently tested. Going right-to-left ensures each item is counted at most once. If you go left-to-right, you get the unbounded knapsack instead.

3. **Pseudo-polynomial complexity:** O(n*W) looks polynomial, but W can be exponentially large relative to the input size (number of bits). This is why knapsack is NP-complete despite having a "polynomial-looking" DP solution.

4. **Recovering the chosen items:** After filling the 2D table, backtrack from dp[n][W]. If dp[i][w] != dp[i-1][w], item i was taken; move to dp[i-1][w-wt[i-1]]. Otherwise, item i was skipped; move to dp[i-1][w].

5. **Common variants:**
   - Unbounded knapsack: each item has unlimited copies (iterate left-to-right in 1D)
   - Fractional knapsack: can take fractions of items (greedy by value/weight ratio -- not DP)
   - Subset sum: special case where values = weights, asking if we can hit exactly W

6. **Interview pattern:** Many problems reduce to knapsack -- partition equal subset sum, target sum, minimum subset difference. Recognizing the knapsack structure is a key skill.
