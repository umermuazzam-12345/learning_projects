# Lesson 4: Maximum Subarray (Kadane's Algorithm)

## Problem Statement

Given an integer array `nums`, find the **contiguous subarray** (containing at least one number) which has the largest sum, and return that sum.

### Examples

```
Input:  [-2, 1, -3, 4, -1, 2, 1, -5, 4]
Output: 6
Explanation: The subarray [4, -1, 2, 1] has the largest sum = 6

Input:  [1]
Output: 1

Input:  [-1, -2, -3]
Output: -1  (the least negative single element)
```

---

## Step-by-Step Approach

### Approach 1: Brute Force

1. Try every possible subarray (every start and end combination)
2. Calculate the sum of each subarray
3. Keep track of the maximum

### Approach 2: Kadane's Algorithm (Optimal)

The key insight: **at each position, decide whether to extend the previous subarray or start a new one.**

1. Initialize `currentSum = nums[0]` and `maxSum = nums[0]`
2. Loop from index 1 to the end:
   - `currentSum = max(nums[i], currentSum + nums[i])`
     - This means: "Is it better to start fresh at nums[i] or extend the previous subarray?"
   - `maxSum = max(maxSum, currentSum)`
     - Update the best answer we've seen so far
3. Return `maxSum`

**Why this works**: If the running sum becomes negative, it would only drag down future sums. So we "reset" by starting a new subarray at the current element.

---

## Solution in JavaScript

```javascript
// Approach 1: Brute Force - O(n^2) time, O(1) space
function maxSubArrayBrute(nums) {
    let maxSum = -Infinity;

    for (let i = 0; i < nums.length; i++) {
        let currentSum = 0;
        for (let j = i; j < nums.length; j++) {
            currentSum += nums[j];
            maxSum = Math.max(maxSum, currentSum);
        }
    }

    return maxSum;
}

// Approach 2: Kadane's Algorithm - O(n) time, O(1) space
function maxSubArray(nums) {
    let currentSum = nums[0];
    let maxSum = nums[0];

    for (let i = 1; i < nums.length; i++) {
        // Either extend the previous subarray or start new from here
        currentSum = Math.max(nums[i], currentSum + nums[i]);

        // Update the overall maximum
        maxSum = Math.max(maxSum, currentSum);
    }

    return maxSum;
}

// Test
console.log(maxSubArray([-2, 1, -3, 4, -1, 2, 1, -5, 4])); // 6
console.log(maxSubArray([1]));                                 // 1
console.log(maxSubArray([-1, -2, -3]));                        // -1
console.log(maxSubArray([5, 4, -1, 7, 8]));                   // 23
```

## Solution in Python

```python
# Approach 1: Brute Force - O(n^2) time, O(1) space
def max_sub_array_brute(nums):
    max_sum = float('-inf')

    for i in range(len(nums)):
        current_sum = 0
        for j in range(i, len(nums)):
            current_sum += nums[j]
            max_sum = max(max_sum, current_sum)

    return max_sum

# Approach 2: Kadane's Algorithm - O(n) time, O(1) space
def max_sub_array(nums):
    current_sum = nums[0]
    max_sum = nums[0]

    for i in range(1, len(nums)):
        # Either extend the previous subarray or start new from here
        current_sum = max(nums[i], current_sum + nums[i])

        # Update the overall maximum
        max_sum = max(max_sum, current_sum)

    return max_sum

# Test
print(max_sub_array([-2, 1, -3, 4, -1, 2, 1, -5, 4]))  # 6
print(max_sub_array([1]))                                  # 1
print(max_sub_array([-1, -2, -3]))                         # -1
print(max_sub_array([5, 4, -1, 7, 8]))                    # 23
```

---

## Walkthrough Example

Kadane's on `[-2, 1, -3, 4, -1, 2, 1, -5, 4]`:

```
i=0: currentSum = -2, maxSum = -2  (initialization)

i=1: num=1,  max(1, -2+1) = max(1, -1)  = 1    → currentSum=1,  maxSum=1
i=2: num=-3, max(-3, 1+(-3)) = max(-3, -2) = -2 → currentSum=-2, maxSum=1
i=3: num=4,  max(4, -2+4) = max(4, 2)   = 4    → currentSum=4,  maxSum=4
i=4: num=-1, max(-1, 4+(-1)) = max(-1, 3) = 3   → currentSum=3,  maxSum=4
i=5: num=2,  max(2, 3+2) = max(2, 5)    = 5    → currentSum=5,  maxSum=5
i=6: num=1,  max(1, 5+1) = max(1, 6)    = 6    → currentSum=6,  maxSum=6
i=7: num=-5, max(-5, 6+(-5)) = max(-5, 1) = 1   → currentSum=1,  maxSum=6
i=8: num=4,  max(4, 1+4) = max(4, 5)    = 5    → currentSum=5,  maxSum=6

Result: 6 (subarray [4, -1, 2, 1]) ✓
```

---

## Complexity Analysis

| Approach         | Time   | Space |
|-----------------|--------|-------|
| Brute Force      | O(n^2) | O(1)  |
| Kadane's Algorithm | O(n) | O(1)  |

Kadane's is optimal — O(n) time and O(1) space!

---

## Key Takeaways

1. **Kadane's Algorithm** is a must-know — it appears frequently in interviews
2. The core decision at each step: **extend or restart** — this is the essence of the algorithm
3. It handles all-negative arrays correctly because we initialize with `nums[0]`, not 0
4. This is a form of **dynamic programming** — `currentSum` at each index depends on the previous decision
5. Variation: to find the actual subarray (not just the sum), track the start and end indices when `maxSum` updates
