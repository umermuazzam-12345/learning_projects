# Lesson 23: Coin Change

## Problem Statement

You are given an integer array `coins` representing coins of different denominations and an integer `amount` representing a total amount of money. Return the **fewest number of coins** that you need to make up that amount. If that amount cannot be made up by any combination of the coins, return `-1`.

You may assume you have an **infinite number** of each coin.

### Examples

```
Input: coins = [1, 5, 10, 25], amount = 30
Output: 2
Explanation: 25 + 5 = 30 (2 coins)

Input: coins = [1, 5, 10], amount = 11
Output: 2
Explanation: 10 + 1 = 11 (2 coins)

Input: coins = [2], amount = 3
Output: -1
Explanation: Cannot make 3 with only 2-cent coins

Input: coins = [1], amount = 0
Output: 0
Explanation: 0 coins needed for amount 0
```

**Constraints:**
- 1 <= coins.length <= 12
- 1 <= coins[i] <= 2^31 - 1
- 0 <= amount <= 10^4

---

## Step-by-Step Approach

### Defining the Subproblem

Let `dp[i]` = the minimum number of coins needed to make amount `i`.

**Goal:** Find `dp[amount]`.

### The State Transition

For each amount `i`, we try every coin `c`. If we use coin `c`, we need `1 + dp[i - c]` coins (one coin `c` plus the optimal solution for the remaining amount).

```
dp[i] = min(dp[i - c] + 1) for all coins c where c <= i
```

**Base case:** `dp[0] = 0` (zero coins needed for amount 0).

### Approach 1: Naive Recursion (Brute Force)

Try every combination recursively. For each amount, try subtracting each coin and recurse.

- Time: O(amount^n) where n = number of coin types (exponential)
- Space: O(amount) recursion depth

### Approach 2: Memoization (Top-Down DP)

Cache the minimum coins for each amount we have already computed.

- Time: O(amount * len(coins))
- Space: O(amount)

### Approach 3: Tabulation (Bottom-Up DP)

Build the dp array from amount 0 up to the target amount.

```
dp[0] = 0
dp[1] = min coins for amount 1
dp[2] = min coins for amount 2
...
dp[amount] = answer
```

For each amount i from 1 to amount:
  For each coin c in coins:
    If c <= i and dp[i - c] is not infinity:
      dp[i] = min(dp[i], dp[i - c] + 1)

- Time: O(amount * len(coins))
- Space: O(amount)

---

## Solution in JavaScript

```javascript
// Approach 1: Naive Recursion -- exponential time
function coinChangeNaive(coins, amount) {
    if (amount === 0) return 0;
    if (amount < 0) return -1;

    let minCoins = Infinity;
    for (const coin of coins) {
        const result = coinChangeNaive(coins, amount - coin);
        if (result !== -1) {
            minCoins = Math.min(minCoins, result + 1);
        }
    }
    return minCoins === Infinity ? -1 : minCoins;
}

// Approach 2: Memoization -- O(amount * coins) time
function coinChangeMemo(coins, amount, memo = {}) {
    if (amount === 0) return 0;
    if (amount < 0) return -1;
    if (amount in memo) return memo[amount];

    let minCoins = Infinity;
    for (const coin of coins) {
        const result = coinChangeMemo(coins, amount - coin, memo);
        if (result !== -1) {
            minCoins = Math.min(minCoins, result + 1);
        }
    }
    memo[amount] = minCoins === Infinity ? -1 : minCoins;
    return memo[amount];
}

// Approach 3: Tabulation (Bottom-Up DP) -- O(amount * coins) time, O(amount) space
function coinChange(coins, amount) {
    const dp = new Array(amount + 1).fill(Infinity);
    dp[0] = 0;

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

---

## Solution in Python

```python
from typing import List

# Approach 1: Naive Recursion -- exponential time
def coin_change_naive(coins: List[int], amount: int) -> int:
    if amount == 0:
        return 0
    if amount < 0:
        return -1

    min_coins = float('inf')
    for coin in coins:
        result = coin_change_naive(coins, amount - coin)
        if result != -1:
            min_coins = min(min_coins, result + 1)

    return -1 if min_coins == float('inf') else min_coins

# Approach 2: Memoization -- O(amount * coins) time
def coin_change_memo(coins: List[int], amount: int, memo: dict = None) -> int:
    if memo is None:
        memo = {}
    if amount == 0:
        return 0
    if amount < 0:
        return -1
    if amount in memo:
        return memo[amount]

    min_coins = float('inf')
    for coin in coins:
        result = coin_change_memo(coins, amount - coin, memo)
        if result != -1:
            min_coins = min(min_coins, result + 1)

    memo[amount] = -1 if min_coins == float('inf') else min_coins
    return memo[amount]

# Approach 3: Tabulation (Bottom-Up DP) -- O(amount * coins) time, O(amount) space
def coin_change(coins: List[int], amount: int) -> int:
    dp = [float('inf')] * (amount + 1)
    dp[0] = 0

    for i in range(1, amount + 1):
        for coin in coins:
            if coin <= i and dp[i - coin] != float('inf'):
                dp[i] = min(dp[i], dp[i - coin] + 1)

    return -1 if dp[amount] == float('inf') else dp[amount]
```

---

## Walkthrough Example

**Input:** coins = [1, 5, 10], amount = 11

### Trace: Tabulation Approach

```
Initialize: dp = [0, inf, inf, inf, inf, inf, inf, inf, inf, inf, inf, inf]
                  0   1    2    3    4    5    6    7    8    9   10   11

i=1:  coin=1:  dp[1-1]=dp[0]=0,  dp[1]=min(inf, 0+1)=1
      coin=5:  5>1, skip
      coin=10: 10>1, skip
      dp[1] = 1

i=2:  coin=1:  dp[2-1]=dp[1]=1,  dp[2]=min(inf, 1+1)=2
      dp[2] = 2

i=3:  coin=1:  dp[3-1]=dp[2]=2,  dp[3]=min(inf, 2+1)=3
      dp[3] = 3

i=4:  coin=1:  dp[4-1]=dp[3]=3,  dp[4]=min(inf, 3+1)=4
      dp[4] = 4

i=5:  coin=1:  dp[5-1]=dp[4]=4,  dp[5]=min(inf, 4+1)=5
      coin=5:  dp[5-5]=dp[0]=0,  dp[5]=min(5, 0+1)=1   <-- much better!
      dp[5] = 1

i=6:  coin=1:  dp[5]=1,  dp[6]=min(inf, 1+1)=2
      coin=5:  dp[1]=1,  dp[6]=min(2, 1+1)=2
      dp[6] = 2

i=7:  coin=1:  dp[6]=2,  dp[7]=min(inf, 2+1)=3
      coin=5:  dp[2]=2,  dp[7]=min(3, 2+1)=3
      dp[7] = 3

i=8:  similarly dp[8] = 4

i=9:  similarly dp[9] = 5

i=10: coin=1:  dp[9]=5,   dp[10]=min(inf, 5+1)=6
      coin=5:  dp[5]=1,   dp[10]=min(6, 1+1)=2
      coin=10: dp[0]=0,   dp[10]=min(2, 0+1)=1   <-- one 10-cent coin!
      dp[10] = 1

i=11: coin=1:  dp[10]=1,  dp[11]=min(inf, 1+1)=2
      coin=5:  dp[6]=2,   dp[11]=min(2, 2+1)=3
      coin=10: dp[1]=1,   dp[11]=min(2, 1+1)=2
      dp[11] = 2

Final dp: [0, 1, 2, 3, 4, 1, 2, 3, 4, 5, 1, 2]

Return dp[11] = 2  (using coins 10 + 1)
```

---

## Complexity Analysis

| Approach | Time | Space | Notes |
|---|---|---|---|
| Naive Recursion | O(amount^n) | O(amount) | n = number of coin types; impractical |
| Memoization | O(amount * n) | O(amount) | n = number of coin types |
| Tabulation | O(amount * n) | O(amount) | n = number of coin types; best approach |

Where `n` = len(coins).

---

## Key Takeaways

1. **Identify the state.** The key question: "What information do I need to solve a subproblem?" Here, just the remaining amount. So `dp[i]` = min coins for amount `i`.

2. **Write the state transition clearly.** `dp[i] = min(dp[i - coin] + 1)` for each valid coin. This is the heart of every DP solution.

3. **Initialize carefully.** Use `Infinity` (not 0) as the default for dp entries, because we are minimizing. `dp[0] = 0` is the only known base case.

4. **Greedy does NOT work here.** For coins = [1, 3, 4] and amount = 6, greedy picks 4+1+1 = 3 coins, but optimal is 3+3 = 2 coins. DP considers all options.

5. **This is an "unbounded knapsack" variant** -- you can use each coin unlimited times. Compare with 0/1 Knapsack (Lesson 25) where each item can be used once.

6. **Returning -1 for impossible cases:** Track impossibility by checking if dp[amount] is still Infinity at the end. This is cleaner than special-case handling.

7. **Common follow-up:** "How many ways to make the amount?" (Coin Change II). That changes the DP from minimization to counting.
