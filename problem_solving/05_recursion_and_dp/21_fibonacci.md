# Lesson 21: Fibonacci Number

## Problem Statement

Calculate the **nth Fibonacci number**.

The Fibonacci sequence is defined as:
- F(0) = 0
- F(1) = 1
- F(n) = F(n-1) + F(n-2) for n > 1

The sequence goes: 0, 1, 1, 2, 3, 5, 8, 13, 21, 34, ...

### Examples

```
Input: n = 0
Output: 0

Input: n = 1
Output: 1

Input: n = 5
Output: 5
Explanation: F(5) = F(4) + F(3) = 3 + 2 = 5

Input: n = 10
Output: 55
```

**Constraints:**
- 0 <= n <= 45

---

## Step-by-Step Approach

### Why This Problem Matters

Fibonacci is the "Hello World" of dynamic programming. It perfectly illustrates why naive recursion can be disastrously slow and how memoization and tabulation fix the problem.

### Approach 1: Naive Recursion

Directly translate the mathematical definition into code.

```
fib(n) = fib(n-1) + fib(n-2)
```

**The Recursion Tree for fib(5):**

```
                    fib(5)
                  /        \
             fib(4)         fib(3)
            /      \        /     \
        fib(3)   fib(2)  fib(2)  fib(1)
        /   \    /   \    /   \
    fib(2) fib(1) fib(1) fib(0) fib(1) fib(0)
    /   \
fib(1) fib(0)
```

Notice how `fib(3)` is computed 2 times, `fib(2)` is computed 3 times. For larger n, this redundancy grows exponentially. This is the **overlapping subproblems** property that makes DP applicable.

- Time: O(2^n) -- exponential, each call branches into two
- Space: O(n) -- recursion stack depth

### Approach 2: Memoization (Top-Down DP)

Store results of subproblems so we never recompute them. We still recurse, but we check a cache (memo) first.

**Key insight:** There are only `n+1` unique subproblems (fib(0) through fib(n)). Once each is computed once, every future call is O(1) lookup.

- Time: O(n) -- each subproblem computed once
- Space: O(n) -- memo array + recursion stack

### Approach 3: Tabulation (Bottom-Up DP)

Instead of recursing from the top and caching, build the solution from the bottom up iteratively. Fill a table from fib(0) to fib(n).

- Time: O(n)
- Space: O(n) -- the table

### Approach 4: Space-Optimized

Since fib(n) only depends on fib(n-1) and fib(n-2), we only need two variables, not an entire table.

- Time: O(n)
- Space: O(1)

---

## Solution in JavaScript

```javascript
// Approach 1: Naive Recursion -- O(2^n) time, O(n) space
function fibNaive(n) {
    if (n <= 1) return n;
    return fibNaive(n - 1) + fibNaive(n - 2);
}

// Approach 2: Memoization (Top-Down DP) -- O(n) time, O(n) space
function fibMemo(n, memo = {}) {
    if (n <= 1) return n;
    if (n in memo) return memo[n];
    memo[n] = fibMemo(n - 1, memo) + fibMemo(n - 2, memo);
    return memo[n];
}

// Approach 3: Tabulation (Bottom-Up DP) -- O(n) time, O(n) space
function fibTab(n) {
    if (n <= 1) return n;
    const dp = new Array(n + 1);
    dp[0] = 0;
    dp[1] = 1;
    for (let i = 2; i <= n; i++) {
        dp[i] = dp[i - 1] + dp[i - 2];
    }
    return dp[n];
}

// Approach 4: Space-Optimized -- O(n) time, O(1) space
function fib(n) {
    if (n <= 1) return n;
    let prev2 = 0, prev1 = 1;
    for (let i = 2; i <= n; i++) {
        const curr = prev1 + prev2;
        prev2 = prev1;
        prev1 = curr;
    }
    return prev1;
}
```

---

## Solution in Python

```python
# Approach 1: Naive Recursion -- O(2^n) time, O(n) space
def fib_naive(n: int) -> int:
    if n <= 1:
        return n
    return fib_naive(n - 1) + fib_naive(n - 2)

# Approach 2: Memoization (Top-Down DP) -- O(n) time, O(n) space
def fib_memo(n: int, memo: dict = None) -> int:
    if memo is None:
        memo = {}
    if n <= 1:
        return n
    if n in memo:
        return memo[n]
    memo[n] = fib_memo(n - 1, memo) + fib_memo(n - 2, memo)
    return memo[n]

# Approach 3: Tabulation (Bottom-Up DP) -- O(n) time, O(n) space
def fib_tab(n: int) -> int:
    if n <= 1:
        return n
    dp = [0] * (n + 1)
    dp[1] = 1
    for i in range(2, n + 1):
        dp[i] = dp[i - 1] + dp[i - 2]
    return dp[n]

# Approach 4: Space-Optimized -- O(n) time, O(1) space
def fib(n: int) -> int:
    if n <= 1:
        return n
    prev2, prev1 = 0, 1
    for _ in range(2, n + 1):
        curr = prev1 + prev2
        prev2 = prev1
        prev1 = curr
    return prev1
```

---

## Walkthrough Example

**Input:** n = 6

### Trace: Space-Optimized Approach

```
Initial: prev2 = 0, prev1 = 1

i = 2: curr = 1 + 0 = 1   -> prev2 = 1, prev1 = 1
i = 3: curr = 1 + 1 = 2   -> prev2 = 1, prev1 = 2
i = 4: curr = 2 + 1 = 3   -> prev2 = 2, prev1 = 3
i = 5: curr = 3 + 2 = 5   -> prev2 = 3, prev1 = 5
i = 6: curr = 5 + 3 = 8   -> prev2 = 5, prev1 = 8

Return prev1 = 8
```

**Verify:** F(6) = 0, 1, 1, 2, 3, 5, **8**. Correct.

### Trace: Memoization Approach for n = 5

```
fib(5) -> not in memo, compute fib(4) + fib(3)
  fib(4) -> not in memo, compute fib(3) + fib(2)
    fib(3) -> not in memo, compute fib(2) + fib(1)
      fib(2) -> not in memo, compute fib(1) + fib(0)
        fib(1) -> returns 1 (base case)
        fib(0) -> returns 0 (base case)
      fib(2) = 1, store memo[2] = 1
      fib(1) -> returns 1 (base case)
    fib(3) = 2, store memo[3] = 2
    fib(2) -> found in memo! returns 1      <-- saved work!
  fib(4) = 3, store memo[4] = 3
  fib(3) -> found in memo! returns 2        <-- saved work!
fib(5) = 5, store memo[5] = 5
```

Without memo: 15 function calls. With memo: 9 function calls. The savings grow dramatically with n.

---

## Complexity Analysis

| Approach | Time | Space | Notes |
|---|---|---|---|
| Naive Recursion | O(2^n) | O(n) | Exponential due to redundant calls |
| Memoization | O(n) | O(n) | Each subproblem solved once; memo + call stack |
| Tabulation | O(n) | O(n) | Iterative; no recursion overhead |
| Space-Optimized | O(n) | O(1) | Only two variables needed |

---

## Key Takeaways

1. **Overlapping subproblems** are the hallmark of DP. The naive recursion tree shows the same subproblems being recomputed many times.

2. **Memoization (top-down)** adds a cache to recursion. Think of it as "recursion + remember." You write the recursive solution first, then add a memo.

3. **Tabulation (bottom-up)** builds the answer iteratively from smaller subproblems. It avoids recursion stack overhead and is often faster in practice.

4. **Space optimization** is possible when the current state depends on only a fixed number of previous states. For Fibonacci, we only need the last two values.

5. **The progression** naive recursion -> memoization -> tabulation -> space-optimized is a pattern you will use repeatedly in DP problems. Master it here.

6. Fibonacci is the foundation for understanding problems like Climbing Stairs, House Robber, and many other DP problems that follow the same recurrence pattern.
