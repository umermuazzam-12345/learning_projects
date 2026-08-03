# Lesson 22: Climbing Stairs

## Problem Statement

You are climbing a staircase. It takes `n` steps to reach the top. Each time you can either climb **1 step** or **2 steps**. In how many **distinct ways** can you climb to the top?

### Examples

```
Input: n = 1
Output: 1
Explanation: There is one way: [1]

Input: n = 2
Output: 2
Explanation: Two ways: [1,1] or [2]

Input: n = 3
Output: 3
Explanation: Three ways: [1,1,1], [1,2], [2,1]

Input: n = 5
Output: 8
Explanation: [1,1,1,1,1], [1,1,1,2], [1,1,2,1], [1,2,1,1], [2,1,1,1],
             [1,2,2], [2,1,2], [2,2,1]
```

**Constraints:**
- 1 <= n <= 45

---

## Step-by-Step Approach

### The Key Insight: This IS Fibonacci

To reach step `n`, you must have come from either step `n-1` (took 1 step) or step `n-2` (took 2 steps). Therefore:

```
ways(n) = ways(n-1) + ways(n-2)
```

This is exactly the Fibonacci recurrence! The base cases are:
- ways(1) = 1 (one way: take one step)
- ways(2) = 2 (two ways: [1,1] or [2])

### Approach 1: Naive Recursion

Directly implement the recurrence. This creates the same exponential recursion tree as naive Fibonacci.

```
                    ways(5)
                   /        \
              ways(4)       ways(3)
             /      \       /     \
         ways(3)  ways(2) ways(2) ways(1)
         /    \
    ways(2)  ways(1)
```

- Time: O(2^n)
- Space: O(n) recursion stack

### Approach 2: Memoization (Top-Down DP)

Cache the results of each subproblem. Once ways(k) is computed, never recompute it.

- Time: O(n)
- Space: O(n)

### Approach 3: Tabulation (Bottom-Up DP)

Build an array `dp` where `dp[i]` = number of ways to reach step `i`. Fill it from step 1 to step n.

**State transition:**
```
dp[i] = dp[i-1] + dp[i-2]
```

- Time: O(n)
- Space: O(n)

### Approach 4: Space-Optimized

Since dp[i] only depends on dp[i-1] and dp[i-2], use two variables.

- Time: O(n)
- Space: O(1)

---

## Solution in JavaScript

```javascript
// Approach 1: Naive Recursion -- O(2^n) time
function climbStairsNaive(n) {
    if (n <= 2) return n;
    return climbStairsNaive(n - 1) + climbStairsNaive(n - 2);
}

// Approach 2: Memoization -- O(n) time, O(n) space
function climbStairsMemo(n, memo = {}) {
    if (n <= 2) return n;
    if (n in memo) return memo[n];
    memo[n] = climbStairsMemo(n - 1, memo) + climbStairsMemo(n - 2, memo);
    return memo[n];
}

// Approach 3: Tabulation -- O(n) time, O(n) space
function climbStairsTab(n) {
    if (n <= 2) return n;
    const dp = new Array(n + 1);
    dp[1] = 1;
    dp[2] = 2;
    for (let i = 3; i <= n; i++) {
        dp[i] = dp[i - 1] + dp[i - 2];
    }
    return dp[n];
}

// Approach 4: Space-Optimized -- O(n) time, O(1) space
function climbStairs(n) {
    if (n <= 2) return n;
    let prev2 = 1; // ways to reach step 1
    let prev1 = 2; // ways to reach step 2
    for (let i = 3; i <= n; i++) {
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
# Approach 1: Naive Recursion -- O(2^n) time
def climb_stairs_naive(n: int) -> int:
    if n <= 2:
        return n
    return climb_stairs_naive(n - 1) + climb_stairs_naive(n - 2)

# Approach 2: Memoization -- O(n) time, O(n) space
def climb_stairs_memo(n: int, memo: dict = None) -> int:
    if memo is None:
        memo = {}
    if n <= 2:
        return n
    if n in memo:
        return memo[n]
    memo[n] = climb_stairs_memo(n - 1, memo) + climb_stairs_memo(n - 2, memo)
    return memo[n]

# Approach 3: Tabulation -- O(n) time, O(n) space
def climb_stairs_tab(n: int) -> int:
    if n <= 2:
        return n
    dp = [0] * (n + 1)
    dp[1] = 1
    dp[2] = 2
    for i in range(3, n + 1):
        dp[i] = dp[i - 1] + dp[i - 2]
    return dp[n]

# Approach 4: Space-Optimized -- O(n) time, O(1) space
def climb_stairs(n: int) -> int:
    if n <= 2:
        return n
    prev2, prev1 = 1, 2
    for _ in range(3, n + 1):
        curr = prev1 + prev2
        prev2 = prev1
        prev1 = curr
    return prev1
```

---

## Walkthrough Example

**Input:** n = 5

### Trace: Tabulation Approach

```
Initialize: dp[1] = 1, dp[2] = 2

i = 3: dp[3] = dp[2] + dp[1] = 2 + 1 = 3
i = 4: dp[4] = dp[3] + dp[2] = 3 + 2 = 5
i = 5: dp[5] = dp[4] + dp[3] = 5 + 3 = 8

dp = [_, 1, 2, 3, 5, 8]

Return dp[5] = 8
```

### Trace: Space-Optimized for n = 5

```
Initial: prev2 = 1 (step 1), prev1 = 2 (step 2)

i = 3: curr = 2 + 1 = 3  -> prev2 = 2, prev1 = 3
i = 4: curr = 3 + 2 = 5  -> prev2 = 3, prev1 = 5
i = 5: curr = 5 + 3 = 8  -> prev2 = 5, prev1 = 8

Return prev1 = 8
```

### Enumerating All 8 Ways for n = 5

```
Way 1: 1+1+1+1+1 = 5
Way 2: 1+1+1+2   = 5
Way 3: 1+1+2+1   = 5
Way 4: 1+2+1+1   = 5
Way 5: 2+1+1+1   = 5
Way 6: 1+2+2     = 5
Way 7: 2+1+2     = 5
Way 8: 2+2+1     = 5
```

Count = 8. Matches our answer.

---

## Complexity Analysis

| Approach | Time | Space | Notes |
|---|---|---|---|
| Naive Recursion | O(2^n) | O(n) | Same exponential problem as naive Fibonacci |
| Memoization | O(n) | O(n) | Memo table + recursion stack |
| Tabulation | O(n) | O(n) | dp array of size n+1 |
| Space-Optimized | O(n) | O(1) | Two variables; best practical solution |

---

## Key Takeaways

1. **Recognizing Fibonacci patterns** is critical. Many DP problems reduce to the same recurrence: `f(n) = f(n-1) + f(n-2)`. The moment you see "current depends on the previous two," think Fibonacci.

2. **How to spot the recurrence:** Ask yourself "how did I get to state n?" For climbing stairs, you arrived from step n-1 or step n-2. This directly gives you the recurrence relation.

3. **Base cases matter.** For this problem, ways(1) = 1 and ways(2) = 2 (not 0 and 1 like standard Fibonacci). Always verify your base cases by hand.

4. **Generalization:** If you could climb 1, 2, or 3 steps, the recurrence becomes `dp[i] = dp[i-1] + dp[i-2] + dp[i-3]`. The same DP framework extends naturally.

5. **Interview tip:** Start by explaining the recursive structure, acknowledge it is exponential, then show how memoization or tabulation brings it to O(n). Finish with the space-optimized version. This demonstrates progression of thought.

6. **Relationship to combinatorics:** The number of ways to climb n stairs is equivalent to the number of binary strings of length n with no two consecutive 0s -- just one of many combinatorial connections.
