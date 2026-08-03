# Chapter 5: Arrays, Strings, and Hashing

---

## Part 1: Arrays

Arrays are the most fundamental data structure. Mastering array manipulation techniques is critical for coding interviews, as a large percentage of problems either directly involve arrays or use them as building blocks.

---

### Key Techniques

#### 1. Two Pointer Technique

The two pointer technique uses two indices that move through the array, typically from opposite ends or at different speeds. It reduces nested loops (O(n^2)) to a single pass (O(n)).

**When to use:**
- Sorted array problems
- Finding pairs with a given sum
- Removing duplicates in-place
- Partitioning arrays

```javascript
// Generic two-pointer template (opposite ends)
function twoPointerTemplate(arr) {
  let left = 0;
  let right = arr.length - 1;

  while (left < right) {
    // Process based on some condition
    if (someCondition(arr, left, right)) {
      left++;
    } else {
      right--;
    }
  }
}
```

#### 2. Sliding Window Technique

Maintains a window (subarray) that slides across the array. The window can be fixed-size or variable-size.

**When to use:**
- Subarray/substring problems
- Finding max/min in contiguous segments
- Problems asking for "longest" or "shortest" subarray with a property

```javascript
// Variable-size sliding window template
function slidingWindow(arr) {
  let left = 0;
  let result = 0;

  for (let right = 0; right < arr.length; right++) {
    // Expand window: add arr[right] to current state

    while (windowIsInvalid()) {
      // Shrink window: remove arr[left] from current state
      left++;
    }

    result = Math.max(result, right - left + 1);
  }

  return result;
}
```

#### 3. Kadane's Algorithm

Finds the maximum sum subarray in O(n) time. The key insight: at each position, decide whether to extend the previous subarray or start a new one.

```javascript
function kadane(arr) {
  let maxSoFar = arr[0];
  let maxEndingHere = arr[0];

  for (let i = 1; i < arr.length; i++) {
    maxEndingHere = Math.max(arr[i], maxEndingHere + arr[i]);
    maxSoFar = Math.max(maxSoFar, maxEndingHere);
  }

  return maxSoFar;
}
```

#### 4. Prefix Sum

Pre-computes cumulative sums so that any subarray sum can be calculated in O(1). `sum(i, j) = prefix[j+1] - prefix[i]`.

```javascript
function buildPrefixSum(arr) {
  const prefix = new Array(arr.length + 1).fill(0);
  for (let i = 0; i < arr.length; i++) {
    prefix[i + 1] = prefix[i] + arr[i];
  }
  return prefix;
}

// Sum of subarray from index i to j (inclusive)
function rangeSum(prefix, i, j) {
  return prefix[j + 1] - prefix[i];
}
```

#### 5. Dutch National Flag Algorithm

Partitions an array into three sections in a single pass. Used for problems like sorting an array of 0s, 1s, and 2s (Sort Colors).

```javascript
function dutchNationalFlag(arr) {
  let low = 0;
  let mid = 0;
  let high = arr.length - 1;

  while (mid <= high) {
    if (arr[mid] === 0) {
      [arr[low], arr[mid]] = [arr[mid], arr[low]];
      low++;
      mid++;
    } else if (arr[mid] === 1) {
      mid++;
    } else {
      [arr[mid], arr[high]] = [arr[high], arr[mid]];
      high--;
    }
  }

  return arr;
}
```

---

### Array Problems

---

#### Problem 1: Two Sum

**Problem Statement:**
Given an array of integers `nums` and an integer `target`, return the indices of the two numbers that add up to `target`. You may assume each input has exactly one solution, and you may not use the same element twice.

**Approach:**

*Brute Force:* Check every pair of numbers. O(n^2) time, O(1) space.

*Optimal (Hash Map):* For each number, check if `target - num` already exists in a hash map. If yes, return the indices. Otherwise, store the current number and its index.

```javascript
function twoSum(nums, target) {
  const map = new Map();

  for (let i = 0; i < nums.length; i++) {
    const complement = target - nums[i];

    if (map.has(complement)) {
      return [map.get(complement), i];
    }

    map.set(nums[i], i);
  }

  return []; // No solution found
}

// Example:
// twoSum([2, 7, 11, 15], 9) => [0, 1]
// Because nums[0] + nums[1] = 2 + 7 = 9
```

**Time Complexity:** O(n) -- single pass through the array.
**Space Complexity:** O(n) -- hash map stores up to n elements.

---

#### Problem 2: Best Time to Buy and Sell Stock

**Problem Statement:**
Given an array `prices` where `prices[i]` is the price of a stock on day `i`, find the maximum profit from one transaction (buy one day, sell a later day). If no profit is possible, return 0.

**Approach:**

*Brute Force:* Check every buy-sell pair. O(n^2) time.

*Optimal:* Track the minimum price seen so far. At each price, the potential profit is `price - minPrice`. Track the maximum of these potential profits.

```javascript
function maxProfit(prices) {
  let minPrice = Infinity;
  let maxProfit = 0;

  for (const price of prices) {
    // Update the minimum price seen so far
    minPrice = Math.min(minPrice, price);
    // Calculate profit if we sell at current price
    maxProfit = Math.max(maxProfit, price - minPrice);
  }

  return maxProfit;
}

// Example:
// maxProfit([7, 1, 5, 3, 6, 4]) => 5
// Buy at 1, sell at 6 => profit = 5
```

**Time Complexity:** O(n)
**Space Complexity:** O(1)

---

#### Problem 3: Maximum Subarray (Kadane's Algorithm)

**Problem Statement:**
Given an integer array `nums`, find the contiguous subarray with the largest sum and return the sum.

**Approach:**

*Brute Force:* Check all subarrays. O(n^2) time.

*Optimal (Kadane's):* Maintain `currentMax` -- the maximum subarray sum ending at the current index. At each element, either extend the previous subarray or start fresh. Track the global maximum.

```javascript
function maxSubArray(nums) {
  let currentMax = nums[0];
  let globalMax = nums[0];

  for (let i = 1; i < nums.length; i++) {
    // Either extend previous subarray or start new one
    currentMax = Math.max(nums[i], currentMax + nums[i]);
    globalMax = Math.max(globalMax, currentMax);
  }

  return globalMax;
}

// Example:
// maxSubArray([-2, 1, -3, 4, -1, 2, 1, -5, 4]) => 6
// Subarray [4, -1, 2, 1] has the largest sum = 6
```

**Time Complexity:** O(n)
**Space Complexity:** O(1)

---

#### Problem 4: Product of Array Except Self

**Problem Statement:**
Given an integer array `nums`, return an array `answer` where `answer[i]` is the product of all elements except `nums[i]`. You must solve it without using division and in O(n) time.

**Approach:**

*Brute Force:* For each element, multiply all other elements. O(n^2).

*Optimal (Prefix/Suffix Products):* Build the result in two passes. First pass (left to right): store the running product of all elements to the left. Second pass (right to left): multiply each position by the running product of all elements to the right.

```javascript
function productExceptSelf(nums) {
  const n = nums.length;
  const result = new Array(n);

  // First pass: result[i] = product of all elements to the left of i
  result[0] = 1;
  for (let i = 1; i < n; i++) {
    result[i] = result[i - 1] * nums[i - 1];
  }

  // Second pass: multiply by product of all elements to the right
  let rightProduct = 1;
  for (let i = n - 1; i >= 0; i--) {
    result[i] *= rightProduct;
    rightProduct *= nums[i];
  }

  return result;
}

// Example:
// productExceptSelf([1, 2, 3, 4]) => [24, 12, 8, 6]
```

**Time Complexity:** O(n)
**Space Complexity:** O(1) -- output array does not count as extra space per the problem.

---

#### Problem 5: Container With Most Water

**Problem Statement:**
Given `n` non-negative integers representing vertical lines at positions 0 to n-1 where line `i` has height `height[i]`, find two lines that together with the x-axis form a container holding the most water.

**Approach:**

*Brute Force:* Check every pair. O(n^2).

*Optimal (Two Pointers):* Start with the widest container (left = 0, right = n-1). The area is `min(height[left], height[right]) * (right - left)`. Move the pointer with the shorter height inward, since that is the only way to potentially find a taller line and increase the area.

```javascript
function maxArea(height) {
  let left = 0;
  let right = height.length - 1;
  let maxWater = 0;

  while (left < right) {
    // Calculate area with current pair of lines
    const width = right - left;
    const h = Math.min(height[left], height[right]);
    maxWater = Math.max(maxWater, width * h);

    // Move the shorter line inward
    if (height[left] < height[right]) {
      left++;
    } else {
      right--;
    }
  }

  return maxWater;
}

// Example:
// maxArea([1,8,6,2,5,4,8,3,7]) => 49
// Lines at index 1 (height 8) and index 8 (height 7): min(8,7) * 7 = 49
```

**Time Complexity:** O(n)
**Space Complexity:** O(1)

---

#### Problem 6: 3Sum

**Problem Statement:**
Given an integer array `nums`, find all unique triplets `[nums[i], nums[j], nums[k]]` such that `i != j != k` and `nums[i] + nums[j] + nums[k] == 0`.

**Approach:**

*Brute Force:* Three nested loops, use a set for deduplication. O(n^3).

*Optimal:* Sort the array. For each element `nums[i]`, use two pointers on the remaining subarray to find pairs that sum to `-nums[i]`. Skip duplicates at each level to avoid duplicate triplets.

```javascript
function threeSum(nums) {
  const result = [];
  nums.sort((a, b) => a - b);

  for (let i = 0; i < nums.length - 2; i++) {
    // Skip duplicate values for the first element
    if (i > 0 && nums[i] === nums[i - 1]) continue;

    // Early termination: if smallest value is positive, no solution
    if (nums[i] > 0) break;

    let left = i + 1;
    let right = nums.length - 1;

    while (left < right) {
      const sum = nums[i] + nums[left] + nums[right];

      if (sum === 0) {
        result.push([nums[i], nums[left], nums[right]]);
        // Skip duplicates
        while (left < right && nums[left] === nums[left + 1]) left++;
        while (left < right && nums[right] === nums[right - 1]) right--;
        left++;
        right--;
      } else if (sum < 0) {
        left++;
      } else {
        right--;
      }
    }
  }

  return result;
}

// Example:
// threeSum([-1, 0, 1, 2, -1, -4]) => [[-1, -1, 2], [-1, 0, 1]]
```

**Time Complexity:** O(n^2) -- sort is O(n log n), two-pointer loop inside a for loop is O(n^2).
**Space Complexity:** O(1) -- ignoring the output array and sort space.

---

#### Problem 7: Next Permutation

**Problem Statement:**
Given an array of integers `nums`, rearrange it into the next lexicographically greater permutation. If no such permutation exists (the array is the largest permutation), rearrange it into the smallest permutation (sorted ascending).

**Approach:**

The algorithm has three steps:
1. From the right, find the first index `i` where `nums[i] < nums[i+1]` (the "pivot").
2. From the right, find the first index `j` where `nums[j] > nums[i]`, and swap them.
3. Reverse the suffix after index `i`.

If no pivot is found (step 1), the entire array is in descending order -- just reverse it.

```javascript
function nextPermutation(nums) {
  const n = nums.length;

  // Step 1: Find the pivot -- the first decreasing element from the right
  let i = n - 2;
  while (i >= 0 && nums[i] >= nums[i + 1]) {
    i--;
  }

  if (i >= 0) {
    // Step 2: Find the rightmost element greater than the pivot
    let j = n - 1;
    while (nums[j] <= nums[i]) {
      j--;
    }
    // Swap pivot with that element
    [nums[i], nums[j]] = [nums[j], nums[i]];
  }

  // Step 3: Reverse the suffix after the pivot position
  let left = i + 1;
  let right = n - 1;
  while (left < right) {
    [nums[left], nums[right]] = [nums[right], nums[left]];
    left++;
    right--;
  }

  return nums;
}

// Example:
// nextPermutation([1, 2, 3]) => [1, 3, 2]
// nextPermutation([3, 2, 1]) => [1, 2, 3]
// nextPermutation([1, 1, 5]) => [1, 5, 1]
```

**Time Complexity:** O(n)
**Space Complexity:** O(1)

---

#### Problem 8: Merge Intervals

**Problem Statement:**
Given an array of `intervals` where `intervals[i] = [start_i, end_i]`, merge all overlapping intervals and return an array of non-overlapping intervals.

**Approach:**

*Brute Force:* Repeatedly scan and merge overlapping pairs. O(n^2).

*Optimal:* Sort intervals by start time. Iterate through and merge: if the current interval overlaps with the last merged interval, extend it. Otherwise, add a new interval.

```javascript
function merge(intervals) {
  if (intervals.length <= 1) return intervals;

  // Sort by start time
  intervals.sort((a, b) => a[0] - b[0]);

  const merged = [intervals[0]];

  for (let i = 1; i < intervals.length; i++) {
    const last = merged[merged.length - 1];
    const current = intervals[i];

    if (current[0] <= last[1]) {
      // Overlapping -- extend the end
      last[1] = Math.max(last[1], current[1]);
    } else {
      // Non-overlapping -- add new interval
      merged.push(current);
    }
  }

  return merged;
}

// Example:
// merge([[1,3],[2,6],[8,10],[15,18]]) => [[1,6],[8,10],[15,18]]
```

**Time Complexity:** O(n log n) -- dominated by sorting.
**Space Complexity:** O(n) -- for the output array.

---

#### Problem 9: Rotate Array

**Problem Statement:**
Given an integer array `nums`, rotate the array to the right by `k` steps.

**Approach:**

*Brute Force:* Shift elements one by one, k times. O(n*k) time.

*Optimal (Reverse):* Three reverses:
1. Reverse the entire array.
2. Reverse the first k elements.
3. Reverse the remaining n-k elements.

```javascript
function rotate(nums, k) {
  k = k % nums.length; // Handle k > length

  function reverse(arr, start, end) {
    while (start < end) {
      [arr[start], arr[end]] = [arr[end], arr[start]];
      start++;
      end--;
    }
  }

  // Reverse entire array, then reverse each part
  reverse(nums, 0, nums.length - 1);
  reverse(nums, 0, k - 1);
  reverse(nums, k, nums.length - 1);

  return nums;
}

// Example:
// rotate([1,2,3,4,5,6,7], 3) => [5,6,7,1,2,3,4]
// Step by step:
// Original:         [1, 2, 3, 4, 5, 6, 7]
// Reverse all:      [7, 6, 5, 4, 3, 2, 1]
// Reverse first 3:  [5, 6, 7, 4, 3, 2, 1]
// Reverse last 4:   [5, 6, 7, 1, 2, 3, 4]
```

**Time Complexity:** O(n)
**Space Complexity:** O(1)

---

#### Problem 10: Trapping Rain Water

**Problem Statement:**
Given `n` non-negative integers representing an elevation map where the width of each bar is 1, compute how much water can be trapped after raining.

**Approach:**

*Brute Force:* For each bar, find the max height to its left and right. Water at that bar = `min(leftMax, rightMax) - height`. O(n^2).

*Optimal (Two Pointers):* Use two pointers from both ends. Maintain `leftMax` and `rightMax`. The pointer with the smaller max moves inward, and water at that position is determined by that smaller max.

```javascript
function trap(height) {
  let left = 0;
  let right = height.length - 1;
  let leftMax = 0;
  let rightMax = 0;
  let water = 0;

  while (left < right) {
    if (height[left] < height[right]) {
      // Left side is the bottleneck
      if (height[left] >= leftMax) {
        leftMax = height[left];
      } else {
        water += leftMax - height[left];
      }
      left++;
    } else {
      // Right side is the bottleneck
      if (height[right] >= rightMax) {
        rightMax = height[right];
      } else {
        water += rightMax - height[right];
      }
      right--;
    }
  }

  return water;
}

// Example:
// trap([0,1,0,2,1,0,1,3,2,1,2,1]) => 6
```

**Time Complexity:** O(n)
**Space Complexity:** O(1)

---

#### Problem 11: Subarray Sum Equals K

**Problem Statement:**
Given an array of integers `nums` and an integer `k`, return the total number of subarrays whose sum equals `k`.

**Approach:**

*Brute Force:* Check all subarrays. O(n^2).

*Optimal (Prefix Sum + Hash Map):* If `prefixSum[j] - prefixSum[i] == k`, then the subarray from `i+1` to `j` sums to k. Store prefix sum frequencies in a hash map. At each index, check how many times `currentSum - k` has appeared.

```javascript
function subarraySum(nums, k) {
  const prefixCounts = new Map();
  prefixCounts.set(0, 1); // Empty prefix has sum 0
  let currentSum = 0;
  let count = 0;

  for (const num of nums) {
    currentSum += num;

    // How many previous prefix sums equal currentSum - k?
    if (prefixCounts.has(currentSum - k)) {
      count += prefixCounts.get(currentSum - k);
    }

    // Record the current prefix sum
    prefixCounts.set(currentSum, (prefixCounts.get(currentSum) || 0) + 1);
  }

  return count;
}

// Example:
// subarraySum([1, 1, 1], 2) => 2
// Subarrays [1,1] starting at index 0 and [1,1] starting at index 1
```

**Time Complexity:** O(n)
**Space Complexity:** O(n)

---

#### Problem 12: Spiral Matrix

**Problem Statement:**
Given an `m x n` matrix, return all elements in spiral order.

**Approach:**

Use four boundaries (top, bottom, left, right) and traverse the matrix in four directions: right across top row, down the right column, left across bottom row, up the left column. After each traversal, shrink the boundary inward.

```javascript
function spiralOrder(matrix) {
  const result = [];
  if (matrix.length === 0) return result;

  let top = 0;
  let bottom = matrix.length - 1;
  let left = 0;
  let right = matrix[0].length - 1;

  while (top <= bottom && left <= right) {
    // Traverse right across the top row
    for (let col = left; col <= right; col++) {
      result.push(matrix[top][col]);
    }
    top++;

    // Traverse down the right column
    for (let row = top; row <= bottom; row++) {
      result.push(matrix[row][right]);
    }
    right--;

    // Traverse left across the bottom row (if rows remain)
    if (top <= bottom) {
      for (let col = right; col >= left; col--) {
        result.push(matrix[bottom][col]);
      }
      bottom--;
    }

    // Traverse up the left column (if columns remain)
    if (left <= right) {
      for (let row = bottom; row >= top; row--) {
        result.push(matrix[row][left]);
      }
      left++;
    }
  }

  return result;
}

// Example:
// spiralOrder([[1,2,3],[4,5,6],[7,8,9]])
// => [1, 2, 3, 6, 9, 8, 7, 4, 5]
```

**Time Complexity:** O(m * n) -- visits every element once.
**Space Complexity:** O(1) -- excluding the output.

---

#### Problem 13: Set Matrix Zeroes

**Problem Statement:**
Given an `m x n` integer matrix, if an element is 0, set its entire row and column to 0. Do it in-place.

**Approach:**

*Brute Force:* Use a separate copy of the matrix. O(m*n) space.

*Optimal:* Use the first row and first column of the matrix itself as markers. Two boolean flags track whether the first row and first column themselves should be zeroed.

```javascript
function setZeroes(matrix) {
  const m = matrix.length;
  const n = matrix[0].length;
  let firstRowZero = false;
  let firstColZero = false;

  // Check if first row has any zeros
  for (let j = 0; j < n; j++) {
    if (matrix[0][j] === 0) firstRowZero = true;
  }

  // Check if first column has any zeros
  for (let i = 0; i < m; i++) {
    if (matrix[i][0] === 0) firstColZero = true;
  }

  // Use first row and column as markers
  for (let i = 1; i < m; i++) {
    for (let j = 1; j < n; j++) {
      if (matrix[i][j] === 0) {
        matrix[i][0] = 0; // Mark the row
        matrix[0][j] = 0; // Mark the column
      }
    }
  }

  // Zero out cells based on markers
  for (let i = 1; i < m; i++) {
    for (let j = 1; j < n; j++) {
      if (matrix[i][0] === 0 || matrix[0][j] === 0) {
        matrix[i][j] = 0;
      }
    }
  }

  // Handle first row
  if (firstRowZero) {
    for (let j = 0; j < n; j++) matrix[0][j] = 0;
  }

  // Handle first column
  if (firstColZero) {
    for (let i = 0; i < m; i++) matrix[i][0] = 0;
  }

  return matrix;
}

// Example:
// setZeroes([[1,1,1],[1,0,1],[1,1,1]])
// => [[1,0,1],[0,0,0],[1,0,1]]
```

**Time Complexity:** O(m * n)
**Space Complexity:** O(1)

---

#### Problem 14: Find Missing Number

**Problem Statement:**
Given an array `nums` containing `n` distinct numbers in the range `[0, n]`, return the one number in the range that is missing.

**Approach:**

*Brute Force:* Sort and scan. O(n log n).

*Optimal (Math):* The sum of 0 to n is `n*(n+1)/2`. Subtract the actual sum. The difference is the missing number. Alternatively, use XOR: `XOR(0..n) XOR XOR(all elements)` gives the missing number.

```javascript
// Math approach
function missingNumber(nums) {
  const n = nums.length;
  const expectedSum = (n * (n + 1)) / 2;
  const actualSum = nums.reduce((sum, num) => sum + num, 0);
  return expectedSum - actualSum;
}

// XOR approach (avoids potential overflow in other languages)
function missingNumberXOR(nums) {
  let xor = nums.length; // Start with n
  for (let i = 0; i < nums.length; i++) {
    xor ^= i ^ nums[i];
  }
  return xor;
}

// Example:
// missingNumber([3, 0, 1]) => 2
// missingNumber([9,6,4,2,3,5,7,0,1]) => 8
```

**Time Complexity:** O(n)
**Space Complexity:** O(1)

---

#### Problem 15: Maximum Product Subarray

**Problem Statement:**
Given an integer array `nums`, find a contiguous subarray that has the largest product and return the product.

**Approach:**

*Brute Force:* Check all subarrays. O(n^2).

*Optimal:* Track both the maximum and minimum product ending at the current position. A negative number can flip a large negative product into a large positive one, so we need to track the minimum as well.

```javascript
function maxProduct(nums) {
  let maxSoFar = nums[0];
  let currentMax = nums[0];
  let currentMin = nums[0];

  for (let i = 1; i < nums.length; i++) {
    const num = nums[i];

    // A negative number flips max and min
    if (num < 0) {
      [currentMax, currentMin] = [currentMin, currentMax];
    }

    // Either extend the subarray or start fresh
    currentMax = Math.max(num, currentMax * num);
    currentMin = Math.min(num, currentMin * num);

    maxSoFar = Math.max(maxSoFar, currentMax);
  }

  return maxSoFar;
}

// Example:
// maxProduct([2, 3, -2, 4]) => 6  (subarray [2, 3])
// maxProduct([-2, 0, -1]) => 0
// maxProduct([-2, 3, -4]) => 24   (entire array: -2 * 3 * -4 = 24)
```

**Time Complexity:** O(n)
**Space Complexity:** O(1)

---

## Part 2: Strings

String problems are extremely common in interviews. Many string problems are array problems in disguise, and the same techniques (two pointers, sliding window, hashing) apply.

---

### Key Techniques

#### 1. Pattern Matching Basics

Pattern matching involves finding occurrences of a pattern within a text. The naive approach checks every starting position in O(n*m) time. The KMP algorithm pre-computes a failure function to skip unnecessary comparisons, achieving O(n+m).

```javascript
// Naive pattern matching
function naiveSearch(text, pattern) {
  const positions = [];
  for (let i = 0; i <= text.length - pattern.length; i++) {
    let match = true;
    for (let j = 0; j < pattern.length; j++) {
      if (text[i + j] !== pattern[j]) {
        match = false;
        break;
      }
    }
    if (match) positions.push(i);
  }
  return positions;
}
```

#### 2. Anagram Detection

Two strings are anagrams if they have the same character frequency. Use a frequency map or a fixed-size array (for lowercase English letters, size 26).

```javascript
function areAnagrams(s1, s2) {
  if (s1.length !== s2.length) return false;
  const freq = new Array(26).fill(0);
  for (let i = 0; i < s1.length; i++) {
    freq[s1.charCodeAt(i) - 97]++;
    freq[s2.charCodeAt(i) - 97]--;
  }
  return freq.every((count) => count === 0);
}
```

#### 3. Palindrome Techniques

A palindrome reads the same forward and backward. Two main approaches:

- **Two pointers from ends:** Compare characters from both ends moving inward.
- **Expand around center:** For finding palindromic substrings, try expanding from each character (and between each pair of characters) as the center.

```javascript
// Check if a string is a palindrome
function isPalindrome(s) {
  let left = 0;
  let right = s.length - 1;
  while (left < right) {
    if (s[left] !== s[right]) return false;
    left++;
    right--;
  }
  return true;
}

// Expand around center (for finding palindromic substrings)
function expandAroundCenter(s, left, right) {
  while (left >= 0 && right < s.length && s[left] === s[right]) {
    left--;
    right++;
  }
  return s.substring(left + 1, right);
}
```

---

### String Problems

---

#### Problem 1: Valid Anagram

**Problem Statement:**
Given two strings `s` and `t`, return `true` if `t` is an anagram of `s` and `false` otherwise.

**Approach:**

*Brute Force:* Sort both strings and compare. O(n log n).

*Optimal:* Count character frequencies. Increment for `s`, decrement for `t`. If all counts are zero, they are anagrams.

```javascript
function isAnagram(s, t) {
  if (s.length !== t.length) return false;

  const freq = new Map();

  for (const char of s) {
    freq.set(char, (freq.get(char) || 0) + 1);
  }

  for (const char of t) {
    if (!freq.has(char) || freq.get(char) === 0) return false;
    freq.set(char, freq.get(char) - 1);
  }

  return true;
}

// Example:
// isAnagram("anagram", "nagaram") => true
// isAnagram("rat", "car") => false
```

**Time Complexity:** O(n)
**Space Complexity:** O(1) -- at most 26 entries for lowercase English.

---

#### Problem 2: Longest Substring Without Repeating Characters

**Problem Statement:**
Given a string `s`, find the length of the longest substring without repeating characters.

**Approach:**

*Brute Force:* Check every substring for uniqueness. O(n^3).

*Optimal (Sliding Window + Hash Set/Map):* Use a sliding window. When a character is repeated, shrink the window from the left until the duplicate is removed. Track the maximum window length.

```javascript
function lengthOfLongestSubstring(s) {
  const charIndex = new Map(); // Stores last seen index of each char
  let maxLen = 0;
  let left = 0;

  for (let right = 0; right < s.length; right++) {
    const char = s[right];

    // If char was seen and is within current window, move left pointer
    if (charIndex.has(char) && charIndex.get(char) >= left) {
      left = charIndex.get(char) + 1;
    }

    charIndex.set(char, right);
    maxLen = Math.max(maxLen, right - left + 1);
  }

  return maxLen;
}

// Example:
// lengthOfLongestSubstring("abcabcbb") => 3  ("abc")
// lengthOfLongestSubstring("bbbbb") => 1      ("b")
// lengthOfLongestSubstring("pwwkew") => 3     ("wke")
```

**Time Complexity:** O(n)
**Space Complexity:** O(min(n, m)) where m is the character set size.

---

#### Problem 3: Longest Palindromic Substring

**Problem Statement:**
Given a string `s`, return the longest palindromic substring in `s`.

**Approach:**

*Brute Force:* Check every substring. O(n^3).

*Optimal (Expand Around Center):* Every palindrome has a center. For odd-length palindromes, the center is one character. For even-length, the center is between two characters. Expand outward from each possible center and track the longest.

```javascript
function longestPalindrome(s) {
  if (s.length < 2) return s;

  let start = 0;
  let maxLen = 1;

  function expandAroundCenter(left, right) {
    while (left >= 0 && right < s.length && s[left] === s[right]) {
      const len = right - left + 1;
      if (len > maxLen) {
        start = left;
        maxLen = len;
      }
      left--;
      right++;
    }
  }

  for (let i = 0; i < s.length; i++) {
    expandAroundCenter(i, i);     // Odd-length palindromes
    expandAroundCenter(i, i + 1); // Even-length palindromes
  }

  return s.substring(start, start + maxLen);
}

// Example:
// longestPalindrome("babad") => "bab" (or "aba")
// longestPalindrome("cbbd") => "bb"
```

**Time Complexity:** O(n^2)
**Space Complexity:** O(1)

---

#### Problem 4: Group Anagrams

**Problem Statement:**
Given an array of strings `strs`, group the anagrams together. You can return the answer in any order.

**Approach:**

*Brute Force:* Compare every pair with frequency counting. O(n^2 * k) where k is average string length.

*Optimal:* For each string, compute a key that is the same for all anagrams. Two common keys: (a) sort the string, or (b) count character frequencies. Group by this key using a hash map.

```javascript
function groupAnagrams(strs) {
  const map = new Map();

  for (const str of strs) {
    // Use sorted string as the key
    const key = str.split("").sort().join("");

    if (!map.has(key)) {
      map.set(key, []);
    }
    map.get(key).push(str);
  }

  return Array.from(map.values());
}

// Alternative with character count key (avoids O(k log k) sort):
function groupAnagramsOptimal(strs) {
  const map = new Map();

  for (const str of strs) {
    // Build a frequency key: "2a1b3c..." style
    const count = new Array(26).fill(0);
    for (const char of str) {
      count[char.charCodeAt(0) - 97]++;
    }
    const key = count.join("#");

    if (!map.has(key)) {
      map.set(key, []);
    }
    map.get(key).push(str);
  }

  return Array.from(map.values());
}

// Example:
// groupAnagrams(["eat","tea","tan","ate","nat","bat"])
// => [["eat","tea","ate"], ["tan","nat"], ["bat"]]
```

**Time Complexity:** O(n * k log k) with sorting key, O(n * k) with counting key (n = number of strings, k = max string length).
**Space Complexity:** O(n * k)

---

#### Problem 5: Minimum Window Substring

**Problem Statement:**
Given two strings `s` and `t`, return the minimum window substring of `s` that contains all characters of `t` (including duplicates). If no such window exists, return `""`.

**Approach:**

*Brute Force:* Check every substring of `s`. O(n^2 * m).

*Optimal (Sliding Window):* Use two pointers and a frequency map. Expand the right pointer to include characters. When all characters of `t` are covered, shrink from the left to minimize the window. Track the smallest valid window.

```javascript
function minWindow(s, t) {
  if (t.length > s.length) return "";

  // Count required characters
  const need = new Map();
  for (const char of t) {
    need.set(char, (need.get(char) || 0) + 1);
  }

  let have = 0;
  const required = need.size; // Number of unique chars to satisfy
  const window = new Map();
  let minLen = Infinity;
  let minStart = 0;
  let left = 0;

  for (let right = 0; right < s.length; right++) {
    const char = s[right];
    window.set(char, (window.get(char) || 0) + 1);

    // Check if this character's requirement is now met
    if (need.has(char) && window.get(char) === need.get(char)) {
      have++;
    }

    // Try to shrink the window while all requirements are met
    while (have === required) {
      const windowSize = right - left + 1;
      if (windowSize < minLen) {
        minLen = windowSize;
        minStart = left;
      }

      // Remove the leftmost character
      const leftChar = s[left];
      window.set(leftChar, window.get(leftChar) - 1);
      if (need.has(leftChar) && window.get(leftChar) < need.get(leftChar)) {
        have--;
      }
      left++;
    }
  }

  return minLen === Infinity ? "" : s.substring(minStart, minStart + minLen);
}

// Example:
// minWindow("ADOBECODEBANC", "ABC") => "BANC"
// minWindow("a", "a") => "a"
// minWindow("a", "aa") => ""
```

**Time Complexity:** O(n + m) where n = |s|, m = |t|. Each character is visited at most twice.
**Space Complexity:** O(m)

---

#### Problem 6: Valid Parentheses

**Problem Statement:**
Given a string `s` containing just the characters `(`, `)`, `{`, `}`, `[`, and `]`, determine if the input string is valid. A string is valid if every open bracket is closed by the same type and in the correct order.

**Approach:**

Use a stack. Push opening brackets onto the stack. When encountering a closing bracket, check that the top of the stack is the matching opening bracket. If the stack is empty at the end, the string is valid.

```javascript
function isValid(s) {
  const stack = [];
  const map = {
    ")": "(",
    "}": "{",
    "]": "[",
  };

  for (const char of s) {
    if (char in map) {
      // Closing bracket: check the top of the stack
      if (stack.length === 0 || stack.pop() !== map[char]) {
        return false;
      }
    } else {
      // Opening bracket: push onto stack
      stack.push(char);
    }
  }

  return stack.length === 0;
}

// Example:
// isValid("()[]{}") => true
// isValid("(]") => false
// isValid("([)]") => false
// isValid("{[]}") => true
```

**Time Complexity:** O(n)
**Space Complexity:** O(n)

---

#### Problem 7: String to Integer (atoi)

**Problem Statement:**
Implement `myAtoi(string s)` which converts a string to a 32-bit signed integer (similar to C's `atoi`). The algorithm: (1) discard leading whitespace, (2) read optional sign, (3) read digits until non-digit, (4) clamp to 32-bit signed range [-2^31, 2^31-1].

**Approach:**

Process the string character by character following the rules. Handle edge cases: leading whitespace, sign, overflow, non-digit characters.

```javascript
function myAtoi(s) {
  const INT_MAX = 2147483647; // 2^31 - 1
  const INT_MIN = -2147483648; // -2^31

  let i = 0;
  const n = s.length;

  // Step 1: Skip leading whitespace
  while (i < n && s[i] === " ") {
    i++;
  }

  // Step 2: Read optional sign
  let sign = 1;
  if (i < n && (s[i] === "+" || s[i] === "-")) {
    sign = s[i] === "-" ? -1 : 1;
    i++;
  }

  // Step 3: Read digits
  let result = 0;
  while (i < n && s[i] >= "0" && s[i] <= "9") {
    const digit = s[i].charCodeAt(0) - "0".charCodeAt(0);

    // Check for overflow before adding the digit
    if (
      result > Math.floor(INT_MAX / 10) ||
      (result === Math.floor(INT_MAX / 10) && digit > INT_MAX % 10)
    ) {
      return sign === 1 ? INT_MAX : INT_MIN;
    }

    result = result * 10 + digit;
    i++;
  }

  return sign * result;
}

// Example:
// myAtoi("42") => 42
// myAtoi("   -42") => -42
// myAtoi("4193 with words") => 4193
// myAtoi("words and 987") => 0
// myAtoi("-91283472332") => -2147483648 (clamped)
```

**Time Complexity:** O(n)
**Space Complexity:** O(1)

---

#### Problem 8: Longest Common Prefix

**Problem Statement:**
Write a function to find the longest common prefix string among an array of strings. If there is no common prefix, return `""`.

**Approach:**

*Brute Force:* Compare all strings character by character against the first string.

*Optimal:* Take the first string as a reference. For each character position, check if all strings have the same character at that position. Stop at the first mismatch or when any string runs out.

```javascript
function longestCommonPrefix(strs) {
  if (strs.length === 0) return "";

  const first = strs[0];

  for (let i = 0; i < first.length; i++) {
    for (let j = 1; j < strs.length; j++) {
      // If we've exceeded a string's length or characters differ
      if (i >= strs[j].length || strs[j][i] !== first[i]) {
        return first.substring(0, i);
      }
    }
  }

  return first;
}

// Example:
// longestCommonPrefix(["flower","flow","flight"]) => "fl"
// longestCommonPrefix(["dog","racecar","car"]) => ""
```

**Time Complexity:** O(S) where S is the sum of all characters in all strings.
**Space Complexity:** O(1)

---

#### Problem 9: Count and Say

**Problem Statement:**
The count-and-say sequence starts with "1" and each subsequent term describes the previous term. "1" is read as "one 1" = "11". "11" is read as "two 1s" = "21". Given `n`, return the nth term.

Sequence: "1", "11", "21", "1211", "111221", ...

**Approach:**

Iteratively build each term from the previous one. For each term, scan through the string counting consecutive identical digits, then append the count followed by the digit.

```javascript
function countAndSay(n) {
  let result = "1";

  for (let i = 1; i < n; i++) {
    let next = "";
    let count = 1;

    for (let j = 1; j < result.length; j++) {
      if (result[j] === result[j - 1]) {
        count++;
      } else {
        next += count + result[j - 1];
        count = 1;
      }
    }

    // Append the last group
    next += count + result[result.length - 1];
    result = next;
  }

  return result;
}

// Example:
// countAndSay(1) => "1"
// countAndSay(4) => "1211"
// countAndSay(5) => "111221"
```

**Time Complexity:** O(n * m) where m is the length of the term at each step (grows exponentially but is bounded in practice).
**Space Complexity:** O(m)

---

#### Problem 10: Zigzag Conversion

**Problem Statement:**
Given a string `s` and a number of rows `numRows`, arrange the characters in a zigzag pattern on the given number of rows, then read line by line. For example, "PAYPALISHIRING" with 3 rows:

```
P   A   H   N
A P L S I I G
Y   I   R
```

Reading line by line gives: "PAHNAPLSIIGYIR".

**Approach:**

*Simulation:* Create an array of strings (one per row). Traverse the input string, appending each character to the appropriate row. The row index oscillates up and down: increment until you reach the last row, then decrement until you reach the first row.

```javascript
function convert(s, numRows) {
  if (numRows === 1 || numRows >= s.length) return s;

  const rows = new Array(numRows).fill("");
  let currentRow = 0;
  let goingDown = false;

  for (const char of s) {
    rows[currentRow] += char;

    // Change direction at the top or bottom row
    if (currentRow === 0 || currentRow === numRows - 1) {
      goingDown = !goingDown;
    }

    currentRow += goingDown ? 1 : -1;
  }

  return rows.join("");
}

// Example:
// convert("PAYPALISHIRING", 3) => "PAHNAPLSIIGYIR"
// convert("PAYPALISHIRING", 4) => "PINALSIGYAHRPI"
// convert("A", 1) => "A"
```

**Time Complexity:** O(n)
**Space Complexity:** O(n)

---

## Part 3: Hashing

Hash maps and hash sets provide O(1) average-case lookup, insertion, and deletion. They are the backbone of many optimal solutions.

---

### Hash Map/Set Usage Patterns

#### 1. Frequency Counting

Count occurrences of elements. Used in anagram detection, majority element, top-k problems.

```javascript
function frequencyCount(arr) {
  const freq = new Map();
  for (const item of arr) {
    freq.set(item, (freq.get(item) || 0) + 1);
  }
  return freq;
}
```

#### 2. Existence Checking

Use a Set to track seen elements. O(1) lookup instead of O(n) scan.

```javascript
function hasDuplicate(arr) {
  const seen = new Set();
  for (const item of arr) {
    if (seen.has(item)) return true;
    seen.add(item);
  }
  return false;
}
```

#### 3. Complement/Pair Finding

Store elements (or their complements) in a map to find pairs satisfying a condition (e.g., Two Sum).

#### 4. Grouping

Group elements by a computed key (e.g., Group Anagrams uses sorted string or frequency signature as key).

#### 5. Index Mapping

Store the last-seen (or first-seen) index of each value for problems requiring index-based lookups.

---

### Hashing Problems

Many problems from the Arrays and Strings sections above already rely heavily on hashing (Two Sum, Subarray Sum Equals K, Group Anagrams, Longest Substring Without Repeating Characters, Minimum Window Substring). Below are additional hashing-focused problems.

---

#### Problem 1: Contains Duplicate

**Problem Statement:**
Given an integer array `nums`, return `true` if any value appears at least twice.

**Approach:**

Use a hash set. If a value is already in the set when you encounter it, return true.

```javascript
function containsDuplicate(nums) {
  const seen = new Set();
  for (const num of nums) {
    if (seen.has(num)) return true;
    seen.add(num);
  }
  return false;
}

// Example:
// containsDuplicate([1, 2, 3, 1]) => true
// containsDuplicate([1, 2, 3, 4]) => false
```

**Time Complexity:** O(n)
**Space Complexity:** O(n)

---

#### Problem 2: Top K Frequent Elements

**Problem Statement:**
Given an integer array `nums` and an integer `k`, return the `k` most frequent elements. You may return the answer in any order.

**Approach:**

*Brute Force:* Count frequencies, sort by frequency. O(n log n).

*Optimal (Bucket Sort):* Count frequencies with a map. Create an array of buckets where index = frequency. Iterate from the highest bucket to collect the top k elements.

```javascript
function topKFrequent(nums, k) {
  // Step 1: Count frequencies
  const freq = new Map();
  for (const num of nums) {
    freq.set(num, (freq.get(num) || 0) + 1);
  }

  // Step 2: Bucket sort -- bucket[i] contains numbers with frequency i
  const buckets = new Array(nums.length + 1).fill(null).map(() => []);
  for (const [num, count] of freq) {
    buckets[count].push(num);
  }

  // Step 3: Collect top k from highest frequency bucket down
  const result = [];
  for (let i = buckets.length - 1; i >= 0 && result.length < k; i--) {
    for (const num of buckets[i]) {
      result.push(num);
      if (result.length === k) break;
    }
  }

  return result;
}

// Example:
// topKFrequent([1,1,1,2,2,3], 2) => [1, 2]
// topKFrequent([1], 1) => [1]
```

**Time Complexity:** O(n)
**Space Complexity:** O(n)

---

#### Problem 3: Longest Consecutive Sequence

**Problem Statement:**
Given an unsorted array of integers `nums`, return the length of the longest consecutive elements sequence. Must run in O(n) time.

**Approach:**

*Brute Force:* Sort and scan. O(n log n).

*Optimal (Hash Set):* Put all numbers in a set. For each number, check if it is the start of a sequence (i.e., `num - 1` is not in the set). If it is, count consecutive numbers from that start. Track the longest.

```javascript
function longestConsecutive(nums) {
  const numSet = new Set(nums);
  let longest = 0;

  for (const num of numSet) {
    // Only start counting from the beginning of a sequence
    if (!numSet.has(num - 1)) {
      let currentNum = num;
      let currentStreak = 1;

      while (numSet.has(currentNum + 1)) {
        currentNum++;
        currentStreak++;
      }

      longest = Math.max(longest, currentStreak);
    }
  }

  return longest;
}

// Example:
// longestConsecutive([100, 4, 200, 1, 3, 2]) => 4
// The sequence is [1, 2, 3, 4]
```

**Time Complexity:** O(n) -- each number is visited at most twice.
**Space Complexity:** O(n)

---

#### Problem 4: Valid Sudoku

**Problem Statement:**
Determine if a 9x9 Sudoku board is valid. Only the filled cells need to be validated: each row, each column, and each of the 9 sub-boxes must contain the digits 1-9 without repetition.

**Approach:**

Use hash sets for each row, column, and 3x3 box. Iterate through the board once and check for duplicates in each group.

```javascript
function isValidSudoku(board) {
  const rows = Array.from({ length: 9 }, () => new Set());
  const cols = Array.from({ length: 9 }, () => new Set());
  const boxes = Array.from({ length: 9 }, () => new Set());

  for (let r = 0; r < 9; r++) {
    for (let c = 0; c < 9; c++) {
      const val = board[r][c];
      if (val === ".") continue;

      // Determine which 3x3 box this cell belongs to
      const boxIndex = Math.floor(r / 3) * 3 + Math.floor(c / 3);

      if (rows[r].has(val) || cols[c].has(val) || boxes[boxIndex].has(val)) {
        return false;
      }

      rows[r].add(val);
      cols[c].add(val);
      boxes[boxIndex].add(val);
    }
  }

  return true;
}
```

**Time Complexity:** O(1) -- the board is always 9x9 (81 cells).
**Space Complexity:** O(1) -- bounded by 9x9 board size.

---

#### Problem 5: Encode and Decode Strings

**Problem Statement:**
Design an algorithm to encode a list of strings into a single string and decode it back. The encoding must handle any characters, including delimiters.

**Approach:**

Use a length-prefix encoding. For each string, store `length + '#' + string`. During decoding, read the length, skip the '#', and extract exactly that many characters.

```javascript
function encode(strs) {
  let encoded = "";
  for (const str of strs) {
    encoded += str.length + "#" + str;
  }
  return encoded;
}

function decode(s) {
  const result = [];
  let i = 0;

  while (i < s.length) {
    // Find the '#' delimiter
    let j = i;
    while (s[j] !== "#") {
      j++;
    }

    const len = parseInt(s.substring(i, j));
    const str = s.substring(j + 1, j + 1 + len);
    result.push(str);
    i = j + 1 + len;
  }

  return result;
}

// Example:
// encode(["hello", "world"]) => "5#hello5#world"
// decode("5#hello5#world") => ["hello", "world"]
// Works with special chars: encode(["a#b", "c"]) => "3#a#b1#c"
```

**Time Complexity:** O(n) for both encode and decode, where n is total characters.
**Space Complexity:** O(n)

---

#### Problem 6: Majority Element

**Problem Statement:**
Given an array `nums` of size `n`, return the majority element (the element that appears more than n/2 times). You may assume the majority element always exists.

**Approach:**

*Hash Map:* Count frequencies, return the element with count > n/2. O(n) time, O(n) space.

*Optimal (Boyer-Moore Voting):* Maintain a candidate and a count. When count drops to zero, pick a new candidate. The majority element will survive as the final candidate.

```javascript
// Hash map approach
function majorityElementHash(nums) {
  const freq = new Map();
  for (const num of nums) {
    const count = (freq.get(num) || 0) + 1;
    if (count > nums.length / 2) return num;
    freq.set(num, count);
  }
}

// Boyer-Moore Voting Algorithm
function majorityElement(nums) {
  let candidate = nums[0];
  let count = 1;

  for (let i = 1; i < nums.length; i++) {
    if (count === 0) {
      candidate = nums[i];
      count = 1;
    } else if (nums[i] === candidate) {
      count++;
    } else {
      count--;
    }
  }

  return candidate;
}

// Example:
// majorityElement([3, 2, 3]) => 3
// majorityElement([2, 2, 1, 1, 1, 2, 2]) => 2
```

**Time Complexity:** O(n)
**Space Complexity:** O(1) for Boyer-Moore, O(n) for hash map.

---

### Quick Reference: When to Use Hashing

| Pattern | Data Structure | Example Problem |
|---------|---------------|-----------------|
| Check existence | Set | Contains Duplicate |
| Count frequency | Map | Top K Frequent, Majority Element |
| Find complement | Map | Two Sum |
| Group by key | Map | Group Anagrams |
| Track window state | Map | Min Window Substring |
| Prefix sum + count | Map | Subarray Sum Equals K |
| Detect sequence start | Set | Longest Consecutive Sequence |

---

## Summary Cheat Sheet

| Technique | When to Use | Time |
|-----------|------------|------|
| Two Pointers | Sorted arrays, pair finding, partitioning | O(n) |
| Sliding Window | Subarray/substring optimization | O(n) |
| Kadane's | Maximum subarray sum | O(n) |
| Prefix Sum | Range sum queries, subarray sums | O(n) build, O(1) query |
| Dutch National Flag | 3-way partition | O(n) |
| Hash Map/Set | Lookup, counting, grouping | O(1) per op |
| Expand Around Center | Palindromic substrings | O(n^2) |
| Sort + Two Pointers | k-Sum problems | O(n^2) for 3Sum |
