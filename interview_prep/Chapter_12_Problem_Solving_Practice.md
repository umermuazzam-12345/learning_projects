# Chapter 12: Problem Solving Practice --- Most Frequently Asked Interview Questions

This chapter is your focused practice set of the most commonly asked coding problems in tech interviews. Whether you are facing a startup or a top product company, these 95 problems cover the patterns that come up again and again.

**How each problem is structured:**
- Clear problem statement
- Example with input/output
- Intuition / "How to think about it" in plain, conversational language
- Step-by-step dry run on the example
- Clean JavaScript solution with inline comments
- Time and Space complexity
- Edge cases to watch for

No fluff. Just the problems, the thinking, and the code. Let's go.

---

## Section 1: Warm-Up (Easy --- Build Confidence)

These are the problems you should be able to solve in your sleep. They build your fluency with loops, conditionals, and basic data structures.

---

### 1. Reverse a String

**Problem:** Given a string, return it reversed.

**Example:**
- Input: `"hello"`
- Output: `"olleh"`

**Intuition:** Think of reading the string from the last character to the first. You can also use two pointers swapping from both ends towards the middle.

**Dry Run:**
```
"hello"
 Start from end: o, l, l, e, h
 Result: "olleh"
```

**Solution:**

```javascript
// Approach 1: Built-in methods
function reverseString(str) {
  return str.split('').reverse().join('');
}

// Approach 2: Two pointers (more interview-friendly)
function reverseString2(str) {
  const arr = str.split('');
  let left = 0;
  let right = arr.length - 1;

  while (left < right) {
    // Swap characters at left and right
    [arr[left], arr[right]] = [arr[right], arr[left]];
    left++;
    right--;
  }

  return arr.join('');
}
```

**Complexity:** Time O(n), Space O(n) for the character array.

**Edge Cases:** Empty string, single character, string with spaces.

---

### 2. Check if a String is a Palindrome

**Problem:** Given a string, check if it reads the same forwards and backwards.

**Example:**
- Input: `"racecar"` --> Output: `true`
- Input: `"hello"` --> Output: `false`

**Intuition:** Compare the first character with the last, the second with the second-to-last, and so on. If any pair doesn't match, it is not a palindrome.

**Dry Run:**
```
"racecar"
 left=0 (r) vs right=6 (r) -> match
 left=1 (a) vs right=5 (a) -> match
 left=2 (c) vs right=4 (c) -> match
 left=3 (e) vs right=3 -> pointers crossed, done
 Result: true
```

**Solution:**

```javascript
function isPalindrome(str) {
  let left = 0;
  let right = str.length - 1;

  while (left < right) {
    if (str[left] !== str[right]) return false;
    left++;
    right--;
  }

  return true;
}
```

**Complexity:** Time O(n), Space O(1).

**Edge Cases:** Empty string (true), single character (true), even-length palindromes like "abba".

---

### 3. Find the Largest Number in an Array

**Problem:** Given an array of numbers, find the largest one.

**Example:**
- Input: `[3, 7, 2, 9, 1]`
- Output: `9`

**Intuition:** Walk through the array keeping track of the biggest number you have seen so far. If the current number is bigger, update your tracker.

**Dry Run:**
```
[3, 7, 2, 9, 1]
 max = 3
 7 > 3 -> max = 7
 2 < 7 -> skip
 9 > 7 -> max = 9
 1 < 9 -> skip
 Result: 9
```

**Solution:**

```javascript
function findMax(arr) {
  let max = arr[0];

  for (let i = 1; i < arr.length; i++) {
    if (arr[i] > max) {
      max = arr[i];
    }
  }

  return max;
}
```

**Complexity:** Time O(n), Space O(1).

**Edge Cases:** Array with one element, all elements the same, array with negative numbers.

---

### 4. Count Vowels in a String

**Problem:** Given a string, count how many vowels (a, e, i, o, u) it contains.

**Example:**
- Input: `"hello world"`
- Output: `3`

**Intuition:** Go through each character and check if it is a vowel. If yes, increment your counter.

**Dry Run:**
```
"hello world"
 h -> no
 e -> yes (count=1)
 l -> no
 l -> no
 o -> yes (count=2)
 (space) -> no
 w -> no
 o -> yes (count=3)
 r -> no
 l -> no
 d -> no
 Result: 3
```

**Solution:**

```javascript
function countVowels(str) {
  const vowels = new Set(['a', 'e', 'i', 'o', 'u']);
  let count = 0;

  for (const char of str.toLowerCase()) {
    if (vowels.has(char)) {
      count++;
    }
  }

  return count;
}
```

**Complexity:** Time O(n), Space O(1).

**Edge Cases:** Empty string, string with no vowels, uppercase letters.

---

### 5. FizzBuzz

**Problem:** Print numbers from 1 to n. For multiples of 3 print "Fizz", multiples of 5 print "Buzz", multiples of both print "FizzBuzz".

**Example:**
- Input: `n = 15`
- Output: `[1, 2, "Fizz", 4, "Buzz", "Fizz", 7, 8, "Fizz", "Buzz", 11, "Fizz", 13, 14, "FizzBuzz"]`

**Intuition:** Check divisibility with modulo. Check for 15 (both) first, then 3, then 5, otherwise just the number.

**Dry Run:**
```
i=1: not divisible by 3 or 5 -> 1
i=2: not divisible by 3 or 5 -> 2
i=3: divisible by 3 -> "Fizz"
...
i=15: divisible by both -> "FizzBuzz"
```

**Solution:**

```javascript
function fizzBuzz(n) {
  const result = [];

  for (let i = 1; i <= n; i++) {
    if (i % 15 === 0) result.push("FizzBuzz");
    else if (i % 3 === 0) result.push("Fizz");
    else if (i % 5 === 0) result.push("Buzz");
    else result.push(i);
  }

  return result;
}
```

**Complexity:** Time O(n), Space O(n) for the result array.

**Edge Cases:** n = 0, n = 1.

---

### 6. Find Factorial (Iterative + Recursive)

**Problem:** Given a non-negative integer n, find n! (n factorial).

**Example:**
- Input: `5`
- Output: `120` (5 x 4 x 3 x 2 x 1 = 120)

**Intuition:** Factorial is just multiplying all numbers from 1 up to n. Iteratively, you loop and multiply. Recursively, n! = n * (n-1)! with base case 0! = 1.

**Dry Run (iterative):**
```
n = 5
 result = 1
 i=1: result = 1*1 = 1
 i=2: result = 1*2 = 2
 i=3: result = 2*3 = 6
 i=4: result = 6*4 = 24
 i=5: result = 24*5 = 120
```

**Solution:**

```javascript
// Iterative
function factorialIterative(n) {
  let result = 1;
  for (let i = 2; i <= n; i++) {
    result *= i;
  }
  return result;
}

// Recursive
function factorialRecursive(n) {
  if (n <= 1) return 1;       // base case
  return n * factorialRecursive(n - 1);  // recursive step
}
```

**Complexity:** Time O(n), Space O(1) iterative / O(n) recursive (call stack).

**Edge Cases:** n = 0 (returns 1), n = 1.

---

### 7. Check if a Number is Prime

**Problem:** Given a number, determine if it is a prime number (divisible only by 1 and itself).

**Example:**
- Input: `7` --> Output: `true`
- Input: `12` --> Output: `false`

**Intuition:** You only need to check divisors up to the square root of n. Why? Because if n = a * b, one of them must be less than or equal to sqrt(n).

**Dry Run:**
```
n = 7, sqrt(7) ≈ 2.64
 Check 2: 7 % 2 = 1 (not divisible)
 Done. 7 is prime.

n = 12, sqrt(12) ≈ 3.46
 Check 2: 12 % 2 = 0 (divisible!) -> not prime
```

**Solution:**

```javascript
function isPrime(n) {
  if (n < 2) return false;

  for (let i = 2; i <= Math.sqrt(n); i++) {
    if (n % i === 0) return false;  // found a divisor
  }

  return true;
}
```

**Complexity:** Time O(sqrt(n)), Space O(1).

**Edge Cases:** n = 0, 1 (not prime), n = 2 (smallest prime), negative numbers.

---

### 8. Sum of All Numbers in an Array

**Problem:** Given an array of numbers, return their sum.

**Example:**
- Input: `[1, 2, 3, 4, 5]`
- Output: `15`

**Intuition:** Walk through the array, adding each number to a running total.

**Dry Run:**
```
[1, 2, 3, 4, 5]
 sum = 0
 +1 = 1, +2 = 3, +3 = 6, +4 = 10, +5 = 15
```

**Solution:**

```javascript
// Simple loop
function sumArray(arr) {
  let sum = 0;
  for (const num of arr) {
    sum += num;
  }
  return sum;
}

// Using reduce
function sumArrayReduce(arr) {
  return arr.reduce((acc, num) => acc + num, 0);
}
```

**Complexity:** Time O(n), Space O(1).

**Edge Cases:** Empty array (return 0), array with negative numbers.

---

### 9. Remove Duplicates from an Array

**Problem:** Given an array, return a new array with duplicates removed.

**Example:**
- Input: `[1, 2, 2, 3, 4, 4, 5]`
- Output: `[1, 2, 3, 4, 5]`

**Intuition:** A Set only keeps unique values. Convert to Set and back to Array. Alternatively, use a hash map to track what you have seen.

**Dry Run:**
```
[1, 2, 2, 3, 4, 4, 5]
 Set: {1, 2, 3, 4, 5}
 Array: [1, 2, 3, 4, 5]
```

**Solution:**

```javascript
// Approach 1: Using Set
function removeDuplicates(arr) {
  return [...new Set(arr)];
}

// Approach 2: Using a Map (manual)
function removeDuplicates2(arr) {
  const seen = {};
  const result = [];

  for (const num of arr) {
    if (!seen[num]) {
      seen[num] = true;
      result.push(num);
    }
  }

  return result;
}
```

**Complexity:** Time O(n), Space O(n).

**Edge Cases:** Empty array, array with all duplicates, array with no duplicates.

---

### 10. Find the Second Largest Number in an Array

**Problem:** Given an array of numbers, find the second largest.

**Example:**
- Input: `[3, 7, 2, 9, 1]`
- Output: `7`

**Intuition:** Keep track of the largest and the second largest as you walk through the array. When you find a new largest, the old largest becomes the second largest.

**Dry Run:**
```
[3, 7, 2, 9, 1]
 first = -Infinity, second = -Infinity
 3: 3 > first -> second = first(-Inf), first = 3
 7: 7 > first(3) -> second = 3, first = 7
 2: 2 < first, 2 < second(3) -> skip
 9: 9 > first(7) -> second = 7, first = 9
 1: skip
 Result: second = 7
```

**Solution:**

```javascript
function secondLargest(arr) {
  let first = -Infinity;
  let second = -Infinity;

  for (const num of arr) {
    if (num > first) {
      second = first;   // old first becomes second
      first = num;       // new first
    } else if (num > second && num !== first) {
      second = num;      // new second (must be different from first)
    }
  }

  return second === -Infinity ? null : second;
}
```

**Complexity:** Time O(n), Space O(1).

**Edge Cases:** Array with less than 2 elements, all elements the same (no second largest).

---

## Section 2: Array Problems (Most Asked)

Arrays are the most common topic in interviews. Master these patterns and you will handle most array questions.

---

### 11. Two Sum

**Problem:** Given an array of numbers and a target, find two numbers that add up to the target. Return their indices.

**Example:**
- Input: `nums = [2, 7, 11, 15], target = 9`
- Output: `[0, 1]` (because 2 + 7 = 9)

**Intuition:** For each number, you need to find if `target - num` exists in the array. A hash map lets you check this in O(1). As you walk through the array, store each number and its index. Before storing, check if the complement already exists in the map.

**Dry Run:**
```
nums = [2, 7, 11, 15], target = 9
 map = {}
 i=0, num=2: complement = 9-2 = 7, not in map. Store {2: 0}
 i=1, num=7: complement = 9-7 = 2, found in map at index 0! Return [0, 1]
```

**Solution:**

```javascript
function twoSum(nums, target) {
  const map = new Map(); // value -> index

  for (let i = 0; i < nums.length; i++) {
    const complement = target - nums[i];

    if (map.has(complement)) {
      return [map.get(complement), i];
    }

    map.set(nums[i], i);
  }

  return []; // no pair found
}
```

**Complexity:** Time O(n), Space O(n).

**Edge Cases:** No valid pair, negative numbers, duplicate values.

---

### 12. Best Time to Buy and Sell Stock

**Problem:** Given an array of stock prices (one per day), find the maximum profit you can make by buying on one day and selling on a later day.

**Example:**
- Input: `[7, 1, 5, 3, 6, 4]`
- Output: `5` (buy at 1, sell at 6)

**Intuition:** Track the minimum price seen so far. At each day, calculate the profit if you sold today (today's price minus the minimum so far). Keep track of the maximum profit.

**Dry Run:**
```
[7, 1, 5, 3, 6, 4]
 minPrice = 7, maxProfit = 0
 day 1 (price=1): minPrice = 1, profit = 0
 day 2 (price=5): profit = 5-1 = 4, maxProfit = 4
 day 3 (price=3): profit = 3-1 = 2, maxProfit = 4
 day 4 (price=6): profit = 6-1 = 5, maxProfit = 5
 day 5 (price=4): profit = 4-1 = 3, maxProfit = 5
 Result: 5
```

**Solution:**

```javascript
function maxProfit(prices) {
  let minPrice = Infinity;
  let maxProfit = 0;

  for (const price of prices) {
    minPrice = Math.min(minPrice, price);           // track lowest price so far
    maxProfit = Math.max(maxProfit, price - minPrice); // best profit if sold today
  }

  return maxProfit;
}
```

**Complexity:** Time O(n), Space O(1).

**Edge Cases:** Prices always decreasing (profit = 0), array with one element.

---

### 13. Maximum Subarray (Kadane's Algorithm)

**Problem:** Find the contiguous subarray with the largest sum.

**Example:**
- Input: `[-2, 1, -3, 4, -1, 2, 1, -5, 4]`
- Output: `6` (subarray [4, -1, 2, 1])

**Intuition:** At each position, you decide: should I extend the previous subarray or start a new one here? If the running sum is negative, it is better to start fresh from the current element. This is Kadane's idea.

**Dry Run:**
```
[-2, 1, -3, 4, -1, 2, 1, -5, 4]
 currentSum = 0, maxSum = -Infinity
 -2: currentSum = max(-2, 0 + -2) = -2, maxSum = -2
  1: currentSum = max(1, -2 + 1) = 1, maxSum = 1
 -3: currentSum = max(-3, 1 + -3) = -2, maxSum = 1
  4: currentSum = max(4, -2 + 4) = 4, maxSum = 4
 -1: currentSum = max(-1, 4 + -1) = 3, maxSum = 4
  2: currentSum = max(2, 3 + 2) = 5, maxSum = 5
  1: currentSum = max(1, 5 + 1) = 6, maxSum = 6
 -5: currentSum = max(-5, 6 + -5) = 1, maxSum = 6
  4: currentSum = max(4, 1 + 4) = 5, maxSum = 6
 Result: 6
```

**Solution:**

```javascript
function maxSubArray(nums) {
  let currentSum = nums[0];
  let maxSum = nums[0];

  for (let i = 1; i < nums.length; i++) {
    // Either extend the previous subarray or start new from here
    currentSum = Math.max(nums[i], currentSum + nums[i]);
    maxSum = Math.max(maxSum, currentSum);
  }

  return maxSum;
}
```

**Complexity:** Time O(n), Space O(1).

**Edge Cases:** All negative numbers (returns the least negative), single element array.

---

### 14. Move Zeroes to End

**Problem:** Move all zeroes in an array to the end while maintaining the relative order of non-zero elements. Do it in-place.

**Example:**
- Input: `[0, 1, 0, 3, 12]`
- Output: `[1, 3, 12, 0, 0]`

**Intuition:** Use a pointer to track where the next non-zero element should go. Walk through the array and whenever you find a non-zero, place it at the pointer position and advance the pointer. After the loop, fill the rest with zeroes.

**Dry Run:**
```
[0, 1, 0, 3, 12], insertPos = 0
 i=0 (0): skip
 i=1 (1): arr[0] = 1, insertPos = 1
 i=2 (0): skip
 i=3 (3): arr[1] = 3, insertPos = 2
 i=4 (12): arr[2] = 12, insertPos = 3
 Fill rest: arr[3] = 0, arr[4] = 0
 Result: [1, 3, 12, 0, 0]
```

**Solution:**

```javascript
function moveZeroes(nums) {
  let insertPos = 0;

  // Place all non-zero elements at the front
  for (let i = 0; i < nums.length; i++) {
    if (nums[i] !== 0) {
      nums[insertPos] = nums[i];
      insertPos++;
    }
  }

  // Fill remaining positions with zeroes
  while (insertPos < nums.length) {
    nums[insertPos] = 0;
    insertPos++;
  }

  return nums;
}
```

**Complexity:** Time O(n), Space O(1).

**Edge Cases:** No zeroes, all zeroes, single element.

---

### 15. Rotate Array by K Steps

**Problem:** Rotate an array to the right by k steps.

**Example:**
- Input: `nums = [1, 2, 3, 4, 5, 6, 7], k = 3`
- Output: `[5, 6, 7, 1, 2, 3, 4]`

**Intuition:** The trick is to use three reverses. Reverse the whole array, then reverse the first k elements, then reverse the rest. This puts everything in the right place.

**Dry Run:**
```
[1, 2, 3, 4, 5, 6, 7], k = 3
 Step 1 - Reverse all:    [7, 6, 5, 4, 3, 2, 1]
 Step 2 - Reverse 0..k-1: [5, 6, 7, 4, 3, 2, 1]
 Step 3 - Reverse k..end: [5, 6, 7, 1, 2, 3, 4]
```

**Solution:**

```javascript
function rotateArray(nums, k) {
  k = k % nums.length; // handle k > length

  reverse(nums, 0, nums.length - 1);  // reverse entire array
  reverse(nums, 0, k - 1);            // reverse first k elements
  reverse(nums, k, nums.length - 1);  // reverse the rest

  return nums;
}

function reverse(arr, start, end) {
  while (start < end) {
    [arr[start], arr[end]] = [arr[end], arr[start]];
    start++;
    end--;
  }
}
```

**Complexity:** Time O(n), Space O(1).

**Edge Cases:** k = 0, k equals array length (no change), k greater than array length.

---

### 16. Find the Missing Number (1 to N)

**Problem:** Given an array containing n distinct numbers from 0 to n, find the missing one.

**Example:**
- Input: `[3, 0, 1]`
- Output: `2`

**Intuition:** The sum of numbers from 0 to n is n*(n+1)/2. Subtract the actual sum of the array from this expected sum and you get the missing number.

**Dry Run:**
```
[3, 0, 1], n = 3
 Expected sum = 3 * 4 / 2 = 6
 Actual sum = 3 + 0 + 1 = 4
 Missing = 6 - 4 = 2
```

**Solution:**

```javascript
function missingNumber(nums) {
  const n = nums.length;
  const expectedSum = (n * (n + 1)) / 2;
  const actualSum = nums.reduce((sum, num) => sum + num, 0);

  return expectedSum - actualSum;
}
```

**Complexity:** Time O(n), Space O(1).

**Edge Cases:** Missing number is 0 or n, single element array.

---

### 17. Merge Two Sorted Arrays

**Problem:** Given two sorted arrays, merge them into one sorted array.

**Example:**
- Input: `arr1 = [1, 3, 5], arr2 = [2, 4, 6]`
- Output: `[1, 2, 3, 4, 5, 6]`

**Intuition:** Use two pointers, one for each array. Compare the elements at both pointers, pick the smaller one, and advance that pointer. When one array is exhausted, append the rest of the other.

**Dry Run:**
```
arr1 = [1, 3, 5], arr2 = [2, 4, 6]
 i=0, j=0: 1 < 2 -> push 1, i=1
 i=1, j=0: 3 > 2 -> push 2, j=1
 i=1, j=1: 3 < 4 -> push 3, i=2
 i=2, j=1: 5 > 4 -> push 4, j=2
 i=2, j=2: 5 < 6 -> push 5, i=3
 arr1 exhausted, push rest of arr2: 6
 Result: [1, 2, 3, 4, 5, 6]
```

**Solution:**

```javascript
function mergeSorted(arr1, arr2) {
  const result = [];
  let i = 0, j = 0;

  while (i < arr1.length && j < arr2.length) {
    if (arr1[i] <= arr2[j]) {
      result.push(arr1[i]);
      i++;
    } else {
      result.push(arr2[j]);
      j++;
    }
  }

  // Append remaining elements
  while (i < arr1.length) result.push(arr1[i++]);
  while (j < arr2.length) result.push(arr2[j++]);

  return result;
}
```

**Complexity:** Time O(n + m), Space O(n + m).

**Edge Cases:** One or both arrays empty, arrays of different lengths.

---

### 18. Find Duplicate Number

**Problem:** Given an array of n+1 integers where each integer is between 1 and n, find the duplicate. There is exactly one duplicate (but it may appear more than once).

**Example:**
- Input: `[1, 3, 4, 2, 2]`
- Output: `2`

**Intuition:** Floyd's Tortoise and Hare algorithm. Treat the array like a linked list where `arr[i]` points to the next node. Since there is a duplicate, there must be a cycle. Find the cycle entry point.

**Dry Run:**
```
[1, 3, 4, 2, 2]
 Phase 1 (find meeting point):
   slow: 0->1->3->2->4->2 (at index 2)
   fast: 0->3->2->2->2 (meets slow at value 2)

 Phase 2 (find cycle entry):
   slow from start: 0->1->3->2
   slow from meeting: 2->4->2
   They meet at 2. That's the duplicate.
```

**Solution:**

```javascript
function findDuplicate(nums) {
  // Phase 1: Find intersection point
  let slow = nums[0];
  let fast = nums[0];

  do {
    slow = nums[slow];          // move 1 step
    fast = nums[nums[fast]];    // move 2 steps
  } while (slow !== fast);

  // Phase 2: Find cycle entry
  slow = nums[0];
  while (slow !== fast) {
    slow = nums[slow];
    fast = nums[fast];
  }

  return slow;
}
```

**Complexity:** Time O(n), Space O(1).

**Edge Cases:** Duplicate appears many times, duplicate is 1 or n.

---

### 19. Intersection of Two Arrays

**Problem:** Find the common elements between two arrays (each element in the result should be unique).

**Example:**
- Input: `nums1 = [1, 2, 2, 1], nums2 = [2, 2]`
- Output: `[2]`

**Intuition:** Put all elements of one array in a Set. Then check each element of the other array against this Set. Use another Set for the result to avoid duplicates.

**Dry Run:**
```
set1 = {1, 2}
Walk through nums2:
 2 -> in set1, add to result
 2 -> already in result set
Result: [2]
```

**Solution:**

```javascript
function intersection(nums1, nums2) {
  const set1 = new Set(nums1);
  const resultSet = new Set();

  for (const num of nums2) {
    if (set1.has(num)) {
      resultSet.add(num);
    }
  }

  return [...resultSet];
}
```

**Complexity:** Time O(n + m), Space O(n).

**Edge Cases:** No common elements, identical arrays, empty arrays.

---

### 20. Sort an Array of 0s, 1s, and 2s (Dutch National Flag)

**Problem:** Sort an array containing only 0s, 1s, and 2s in-place in a single pass.

**Example:**
- Input: `[2, 0, 2, 1, 1, 0]`
- Output: `[0, 0, 1, 1, 2, 2]`

**Intuition:** Use three pointers: `low` (boundary for 0s), `mid` (current element), and `high` (boundary for 2s). If mid sees a 0, swap with low. If mid sees a 2, swap with high. If mid sees a 1, just move on.

**Dry Run:**
```
[2, 0, 2, 1, 1, 0], low=0, mid=0, high=5
 mid=0, val=2: swap with high(5) -> [0, 0, 2, 1, 1, 2], high=4
 mid=0, val=0: swap with low(0) -> no change, low=1, mid=1
 mid=1, val=0: swap with low(1) -> no change, low=2, mid=2
 mid=2, val=2: swap with high(4) -> [0, 0, 1, 1, 2, 2], high=3
 mid=2, val=1: mid=3
 mid=3, val=1: mid=4
 mid > high, stop.
 Result: [0, 0, 1, 1, 2, 2]
```

**Solution:**

```javascript
function sortColors(nums) {
  let low = 0, mid = 0, high = nums.length - 1;

  while (mid <= high) {
    if (nums[mid] === 0) {
      [nums[low], nums[mid]] = [nums[mid], nums[low]];
      low++;
      mid++;
    } else if (nums[mid] === 2) {
      [nums[mid], nums[high]] = [nums[high], nums[mid]];
      high--;
      // Don't increment mid, need to check swapped element
    } else {
      mid++; // it's a 1, leave it
    }
  }

  return nums;
}
```

**Complexity:** Time O(n), Space O(1).

**Edge Cases:** All same elements, already sorted, array of length 1.

---

## Section 3: String Problems (Most Asked)

String manipulation questions are everywhere in interviews. Most of them boil down to using hash maps, two pointers, or stacks.

---

### 21. Valid Anagram

**Problem:** Given two strings, determine if one is an anagram of the other (same characters, same frequency, different order).

**Example:**
- Input: `s = "anagram", t = "nagaram"`
- Output: `true`

**Intuition:** Count the frequency of each character in both strings. If they match, it is an anagram. You can use a single frequency map: increment for the first string, decrement for the second. If all counts are zero at the end, it is valid.

**Dry Run:**
```
s = "anagram", t = "nagaram"
 After counting s: {a:3, n:1, g:1, r:1, m:1}
 Decrement with t: n(-1), a(-1), g(-1), a(-1), r(-1), a(-1), m(-1)
 All counts = 0 -> true
```

**Solution:**

```javascript
function isAnagram(s, t) {
  if (s.length !== t.length) return false;

  const freq = {};

  for (const char of s) {
    freq[char] = (freq[char] || 0) + 1;
  }

  for (const char of t) {
    if (!freq[char]) return false;  // char not found or count is 0
    freq[char]--;
  }

  return true;
}
```

**Complexity:** Time O(n), Space O(1) (at most 26 letters).

**Edge Cases:** Different lengths (immediately false), empty strings (true), single characters.

---

### 22. Longest Substring Without Repeating Characters

**Problem:** Given a string, find the length of the longest substring without repeating characters.

**Example:**
- Input: `"abcabcbb"`
- Output: `3` (substring "abc")

**Intuition:** Sliding window. Keep expanding the window to the right. When you hit a character that is already in the window, shrink the window from the left until the duplicate is removed. Use a Set to track what is in the current window.

**Dry Run:**
```
"abcabcbb"
 left=0, set={}
 right=0 (a): add -> set={a}, maxLen=1
 right=1 (b): add -> set={a,b}, maxLen=2
 right=2 (c): add -> set={a,b,c}, maxLen=3
 right=3 (a): duplicate! remove from left. Remove a -> set={b,c}, left=1. Add a -> set={b,c,a}, maxLen=3
 right=4 (b): duplicate! remove b, left=2. Add b -> set={c,a,b}, maxLen=3
 right=5 (c): duplicate! remove c, left=3. Add c -> set={a,b,c}, maxLen=3
 right=6 (b): duplicate! remove a, left=4. Still duplicate. remove b, left=5. Add b -> set={c,b}, maxLen=3
 right=7 (b): duplicate! remove c, left=6. Add b -> duplicate! remove b, left=7. Add b -> set={b}
 Result: 3
```

**Solution:**

```javascript
function lengthOfLongestSubstring(s) {
  const set = new Set();
  let left = 0;
  let maxLen = 0;

  for (let right = 0; right < s.length; right++) {
    // Shrink window until no duplicate
    while (set.has(s[right])) {
      set.delete(s[left]);
      left++;
    }

    set.add(s[right]);
    maxLen = Math.max(maxLen, right - left + 1);
  }

  return maxLen;
}
```

**Complexity:** Time O(n), Space O(min(n, 26)).

**Edge Cases:** Empty string, all same characters (returns 1), all unique characters.

---

### 23. Valid Parentheses (Balanced Brackets)

**Problem:** Given a string containing just `(`, `)`, `{`, `}`, `[`, `]`, determine if the input is valid. Every open bracket must be closed by the same type in the correct order.

**Example:**
- Input: `"({[]})"` --> Output: `true`
- Input: `"([)]"` --> Output: `false`

**Intuition:** Use a stack. Push every opening bracket. When you see a closing bracket, check if the top of the stack is the matching opening bracket. If not, it is invalid. At the end, the stack should be empty.

**Dry Run:**
```
"({[]})"
 ( -> push -> stack: [(]
 { -> push -> stack: [(, {]
 [ -> push -> stack: [(, {, []
 ] -> top is [, match! pop -> stack: [(, {]
 } -> top is {, match! pop -> stack: [(]
 ) -> top is (, match! pop -> stack: []
 Stack empty -> true
```

**Solution:**

```javascript
function isValid(s) {
  const stack = [];
  const map = { ')': '(', '}': '{', ']': '[' };

  for (const char of s) {
    if (char === '(' || char === '{' || char === '[') {
      stack.push(char);
    } else {
      // Closing bracket: check if it matches top of stack
      if (stack.pop() !== map[char]) return false;
    }
  }

  return stack.length === 0; // stack must be empty
}
```

**Complexity:** Time O(n), Space O(n).

**Edge Cases:** Empty string (true), only opening brackets, single character.

---

### 24. First Non-Repeating Character

**Problem:** Given a string, find the first character that does not repeat.

**Example:**
- Input: `"leetcode"`
- Output: `"l"`

**Intuition:** Count the frequency of each character. Then walk through the string again and return the first character with a count of 1.

**Dry Run:**
```
"leetcode"
 freq: {l:1, e:3, t:1, c:1, o:1, d:1}
 Walk: l has count 1 -> return "l"
```

**Solution:**

```javascript
function firstNonRepeating(s) {
  const freq = {};

  // Count frequencies
  for (const char of s) {
    freq[char] = (freq[char] || 0) + 1;
  }

  // Find first with count 1
  for (const char of s) {
    if (freq[char] === 1) return char;
  }

  return null; // all characters repeat
}
```

**Complexity:** Time O(n), Space O(1) (at most 26 letters).

**Edge Cases:** All characters repeat, single character string, empty string.

---

### 25. Count Character Occurrences (Frequency Map)

**Problem:** Given a string, return an object with each character and its frequency.

**Example:**
- Input: `"hello"`
- Output: `{h: 1, e: 1, l: 2, o: 1}`

**Intuition:** Walk through the string and for each character, either initialize its count to 1 or increment it.

**Dry Run:**
```
"hello"
 h -> {h:1}
 e -> {h:1, e:1}
 l -> {h:1, e:1, l:1}
 l -> {h:1, e:1, l:2}
 o -> {h:1, e:1, l:2, o:1}
```

**Solution:**

```javascript
function charFrequency(str) {
  const freq = {};

  for (const char of str) {
    freq[char] = (freq[char] || 0) + 1;
  }

  return freq;
}
```

**Complexity:** Time O(n), Space O(k) where k is the number of unique characters.

**Edge Cases:** Empty string, string with spaces (spaces are counted too).

---

### 26. Reverse Words in a String

**Problem:** Given a string, reverse the order of words.

**Example:**
- Input: `"the sky is blue"`
- Output: `"blue is sky the"`

**Intuition:** Split the string by spaces, reverse the array of words, and join them back.

**Dry Run:**
```
"the sky is blue"
 Split: ["the", "sky", "is", "blue"]
 Reverse: ["blue", "is", "sky", "the"]
 Join: "blue is sky the"
```

**Solution:**

```javascript
function reverseWords(s) {
  return s.trim().split(/\s+/).reverse().join(' ');
}
```

**Complexity:** Time O(n), Space O(n).

**Edge Cases:** Leading/trailing spaces, multiple spaces between words, single word.

---

### 27. Check if Two Strings are Rotations of Each Other

**Problem:** Given two strings, check if one is a rotation of the other.

**Example:**
- Input: `s1 = "abcde", s2 = "cdeab"`
- Output: `true`

**Intuition:** If s2 is a rotation of s1, then s2 must be a substring of s1 + s1. Think about it: "abcde" + "abcde" = "abcdeabcde" contains all possible rotations.

**Dry Run:**
```
s1 = "abcde", s2 = "cdeab"
 s1 + s1 = "abcdeabcde"
 Does it contain "cdeab"? Yes, at index 2.
 Result: true
```

**Solution:**

```javascript
function areRotations(s1, s2) {
  if (s1.length !== s2.length) return false;
  return (s1 + s1).includes(s2);
}
```

**Complexity:** Time O(n), Space O(n).

**Edge Cases:** Different lengths (false), empty strings (true), identical strings (true).

---

### 28. Longest Common Prefix

**Problem:** Find the longest common prefix among an array of strings.

**Example:**
- Input: `["flower", "flow", "flight"]`
- Output: `"fl"`

**Intuition:** Take the first string as the reference. Compare character by character across all strings. Stop as soon as characters don't match or a string runs out.

**Dry Run:**
```
["flower", "flow", "flight"]
 i=0: f, f, f -> match
 i=1: l, l, l -> match
 i=2: o, o, i -> mismatch!
 Result: "fl"
```

**Solution:**

```javascript
function longestCommonPrefix(strs) {
  if (strs.length === 0) return "";

  for (let i = 0; i < strs[0].length; i++) {
    const char = strs[0][i];

    for (let j = 1; j < strs.length; j++) {
      // If we've exceeded a string's length or characters don't match
      if (i >= strs[j].length || strs[j][i] !== char) {
        return strs[0].substring(0, i);
      }
    }
  }

  return strs[0]; // first string is the prefix itself
}
```

**Complexity:** Time O(S) where S is the sum of all characters, Space O(1).

**Edge Cases:** Empty array, array with one string, array with empty string.

---

### 29. String Compression

**Problem:** Compress a string by counting consecutive characters. Example: "aabccc" becomes "a2b1c3".

**Example:**
- Input: `"aabccc"`
- Output: `"a2b1c3"`

**Intuition:** Walk through the string, counting how many times each character appears consecutively. Append the character and its count to the result.

**Dry Run:**
```
"aabccc"
 a: count=2 -> "a2"
 b: count=1 -> "a2b1"
 c: count=3 -> "a2b1c3"
```

**Solution:**

```javascript
function compressString(s) {
  if (s.length === 0) return "";

  let result = "";
  let count = 1;

  for (let i = 1; i <= s.length; i++) {
    if (i < s.length && s[i] === s[i - 1]) {
      count++;
    } else {
      result += s[i - 1] + count;
      count = 1;
    }
  }

  return result;
}
```

**Complexity:** Time O(n), Space O(n).

**Edge Cases:** Empty string, single character, no consecutive duplicates.

---

### 30. Check if String Contains Only Digits

**Problem:** Given a string, check if it contains only digit characters (0-9).

**Example:**
- Input: `"12345"` --> Output: `true`
- Input: `"123a5"` --> Output: `false`

**Intuition:** Check each character: is it between '0' and '9'? You can also use a regex.

**Dry Run:**
```
"123a5"
 1 -> digit
 2 -> digit
 3 -> digit
 a -> not a digit -> return false
```

**Solution:**

```javascript
// Approach 1: Loop
function isOnlyDigits(str) {
  if (str.length === 0) return false;

  for (const char of str) {
    if (char < '0' || char > '9') return false;
  }

  return true;
}

// Approach 2: Regex
function isOnlyDigitsRegex(str) {
  return /^\d+$/.test(str);
}
```

**Complexity:** Time O(n), Space O(1).

**Edge Cases:** Empty string, string with spaces, string with decimal point.

---

## Section 4: Searching & Sorting (Must Know)

You will definitely be asked about binary search and at least one sorting algorithm. Know how they work, not just when to use them.

---

### 31. Binary Search

**Problem:** Given a sorted array, find the index of a target value. Return -1 if not found.

**Example:**
- Input: `arr = [1, 3, 5, 7, 9, 11], target = 7`
- Output: `3`

**Intuition:** Since the array is sorted, check the middle element. If it matches, you are done. If the target is smaller, search the left half. If larger, search the right half. You eliminate half the array each time.

**Dry Run:**
```
[1, 3, 5, 7, 9, 11], target = 7
 left=0, right=5, mid=2: arr[2]=5 < 7 -> left=3
 left=3, right=5, mid=4: arr[4]=9 > 7 -> right=3
 left=3, right=3, mid=3: arr[3]=7 == 7 -> found at index 3
```

**Solution:**

```javascript
function binarySearch(arr, target) {
  let left = 0;
  let right = arr.length - 1;

  while (left <= right) {
    const mid = Math.floor((left + right) / 2);

    if (arr[mid] === target) return mid;
    else if (arr[mid] < target) left = mid + 1;
    else right = mid - 1;
  }

  return -1;
}
```

**Complexity:** Time O(log n), Space O(1).

**Edge Cases:** Target not in array, single element array, target at first or last position.

---

### 32. Find First and Last Occurrence in Sorted Array

**Problem:** Given a sorted array with possible duplicates, find the first and last index of a target value.

**Example:**
- Input: `arr = [5, 7, 7, 8, 8, 10], target = 8`
- Output: `[3, 4]`

**Intuition:** Use binary search twice. First, find the leftmost occurrence (when you find target, keep searching left). Then find the rightmost occurrence (when you find target, keep searching right).

**Dry Run:**
```
[5, 7, 7, 8, 8, 10], target = 8
 Find first: left=0, right=5
   mid=2: arr[2]=7 < 8 -> left=3
   mid=4: arr[4]=8 == 8 -> result=4, right=3 (keep searching left)
   mid=3: arr[3]=8 == 8 -> result=3, right=2
   left>right, first = 3

 Find last: left=0, right=5
   mid=2: arr[2]=7 < 8 -> left=3
   mid=4: arr[4]=8 == 8 -> result=4, left=5 (keep searching right)
   mid=5: arr[5]=10 > 8 -> right=4
   left>right, last = 4

 Result: [3, 4]
```

**Solution:**

```javascript
function searchRange(nums, target) {
  return [findFirst(nums, target), findLast(nums, target)];
}

function findFirst(nums, target) {
  let left = 0, right = nums.length - 1, result = -1;

  while (left <= right) {
    const mid = Math.floor((left + right) / 2);
    if (nums[mid] === target) {
      result = mid;
      right = mid - 1;    // keep searching left
    } else if (nums[mid] < target) left = mid + 1;
    else right = mid - 1;
  }

  return result;
}

function findLast(nums, target) {
  let left = 0, right = nums.length - 1, result = -1;

  while (left <= right) {
    const mid = Math.floor((left + right) / 2);
    if (nums[mid] === target) {
      result = mid;
      left = mid + 1;     // keep searching right
    } else if (nums[mid] < target) left = mid + 1;
    else right = mid - 1;
  }

  return result;
}
```

**Complexity:** Time O(log n), Space O(1).

**Edge Cases:** Target not present, target appears once, all elements are the target.

---

### 33. Search in Rotated Sorted Array

**Problem:** Search for a target in a sorted array that has been rotated at some pivot.

**Example:**
- Input: `nums = [4, 5, 6, 7, 0, 1, 2], target = 0`
- Output: `4`

**Intuition:** Even in a rotated array, one half is always sorted. Check which half is sorted. If the target lies in the sorted half, search there. Otherwise, search the other half.

**Dry Run:**
```
[4, 5, 6, 7, 0, 1, 2], target = 0
 left=0, right=6, mid=3: arr[3]=7
   Left half [4,5,6,7] is sorted (arr[0]=4 <= arr[3]=7)
   Is 0 in [4,7]? No -> search right: left=4
 left=4, right=6, mid=5: arr[5]=1
   Left half [0,1] is sorted (arr[4]=0 <= arr[5]=1)
   Is 0 in [0,1]? Yes -> search left: right=4
 left=4, right=4, mid=4: arr[4]=0 == 0 -> found at 4
```

**Solution:**

```javascript
function searchRotated(nums, target) {
  let left = 0, right = nums.length - 1;

  while (left <= right) {
    const mid = Math.floor((left + right) / 2);

    if (nums[mid] === target) return mid;

    // Check which half is sorted
    if (nums[left] <= nums[mid]) {
      // Left half is sorted
      if (target >= nums[left] && target < nums[mid]) {
        right = mid - 1; // target is in the sorted left half
      } else {
        left = mid + 1;
      }
    } else {
      // Right half is sorted
      if (target > nums[mid] && target <= nums[right]) {
        left = mid + 1; // target is in the sorted right half
      } else {
        right = mid - 1;
      }
    }
  }

  return -1;
}
```

**Complexity:** Time O(log n), Space O(1).

**Edge Cases:** Target not present, array not rotated, single element.

---

### 34. Bubble Sort Implementation

**Problem:** Implement Bubble Sort.

**Example:**
- Input: `[64, 34, 25, 12, 22, 11, 90]`
- Output: `[11, 12, 22, 25, 34, 64, 90]`

**Intuition:** Repeatedly walk through the array comparing adjacent elements and swapping them if they are in the wrong order. After each pass, the largest unsorted element "bubbles" to its correct position. Optimization: if no swaps happen in a pass, the array is sorted.

**Dry Run (first pass):**
```
[64, 34, 25, 12, 22, 11, 90]
 64 > 34 -> swap -> [34, 64, 25, 12, 22, 11, 90]
 64 > 25 -> swap -> [34, 25, 64, 12, 22, 11, 90]
 64 > 12 -> swap -> [34, 25, 12, 64, 22, 11, 90]
 64 > 22 -> swap -> [34, 25, 12, 22, 64, 11, 90]
 64 > 11 -> swap -> [34, 25, 12, 22, 11, 64, 90]
 64 < 90 -> no swap
 After pass 1: 90 is in place
 ...continue passes until sorted
```

**Solution:**

```javascript
function bubbleSort(arr) {
  const n = arr.length;

  for (let i = 0; i < n - 1; i++) {
    let swapped = false;

    for (let j = 0; j < n - 1 - i; j++) {
      if (arr[j] > arr[j + 1]) {
        [arr[j], arr[j + 1]] = [arr[j + 1], arr[j]];
        swapped = true;
      }
    }

    if (!swapped) break; // already sorted
  }

  return arr;
}
```

**Complexity:** Time O(n^2) worst/average, O(n) best (already sorted), Space O(1).

**Edge Cases:** Already sorted, sorted in reverse, all same elements.

---

### 35. Selection Sort Implementation

**Problem:** Implement Selection Sort.

**Example:**
- Input: `[64, 25, 12, 22, 11]`
- Output: `[11, 12, 22, 25, 64]`

**Intuition:** Find the minimum element in the unsorted portion and swap it with the first unsorted element. Repeat for each position.

**Dry Run:**
```
[64, 25, 12, 22, 11]
 i=0: min is 11 (index 4), swap with 64 -> [11, 25, 12, 22, 64]
 i=1: min is 12 (index 2), swap with 25 -> [11, 12, 25, 22, 64]
 i=2: min is 22 (index 3), swap with 25 -> [11, 12, 22, 25, 64]
 i=3: min is 25 (index 3), already in place
 Result: [11, 12, 22, 25, 64]
```

**Solution:**

```javascript
function selectionSort(arr) {
  const n = arr.length;

  for (let i = 0; i < n - 1; i++) {
    let minIdx = i;

    // Find minimum in unsorted portion
    for (let j = i + 1; j < n; j++) {
      if (arr[j] < arr[minIdx]) {
        minIdx = j;
      }
    }

    // Swap minimum with first unsorted position
    if (minIdx !== i) {
      [arr[i], arr[minIdx]] = [arr[minIdx], arr[i]];
    }
  }

  return arr;
}
```

**Complexity:** Time O(n^2) always, Space O(1).

**Edge Cases:** Already sorted, single element, all same values.

---

### 36. Merge Sort Implementation

**Problem:** Implement Merge Sort.

**Example:**
- Input: `[38, 27, 43, 3, 9, 82, 10]`
- Output: `[3, 9, 10, 27, 38, 43, 82]`

**Intuition:** Divide the array in half recursively until you have single-element arrays (which are sorted by definition). Then merge the sorted halves back together. The merge step is where the real work happens.

**Dry Run:**
```
[38, 27, 43, 3, 9, 82, 10]
 Split: [38, 27, 43] and [3, 9, 82, 10]
 Split: [38] [27, 43] | [3, 9] [82, 10]
 ...keep splitting...
 Merge [27] [43] -> [27, 43]
 Merge [38] [27, 43] -> [27, 38, 43]
 ...merge all back...
 Result: [3, 9, 10, 27, 38, 43, 82]
```

**Solution:**

```javascript
function mergeSort(arr) {
  if (arr.length <= 1) return arr; // base case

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

  // Append remaining
  while (i < left.length) result.push(left[i++]);
  while (j < right.length) result.push(right[j++]);

  return result;
}
```

**Complexity:** Time O(n log n) always, Space O(n).

**Edge Cases:** Empty array, single element, already sorted.

---

### 37. Quick Sort Implementation

**Problem:** Implement Quick Sort.

**Example:**
- Input: `[10, 7, 8, 9, 1, 5]`
- Output: `[1, 5, 7, 8, 9, 10]`

**Intuition:** Pick a "pivot" element. Partition the array so all elements smaller than the pivot go left and all larger go right. Recursively sort both sides. The pivot ends up in its correct position after each partition.

**Dry Run:**
```
[10, 7, 8, 9, 1, 5], pivot = 5 (last element)
 Partition: elements < 5 go left, >= 5 go right
 After partition: [1, 5, 8, 9, 10, 7], pivot at index 1
 Recursively sort [1] and [8, 9, 10, 7]
 ...continue until sorted...
```

**Solution:**

```javascript
function quickSort(arr, low = 0, high = arr.length - 1) {
  if (low < high) {
    const pivotIdx = partition(arr, low, high);
    quickSort(arr, low, pivotIdx - 1);   // sort left of pivot
    quickSort(arr, pivotIdx + 1, high);  // sort right of pivot
  }
  return arr;
}

function partition(arr, low, high) {
  const pivot = arr[high]; // choose last element as pivot
  let i = low - 1;        // index of smaller element boundary

  for (let j = low; j < high; j++) {
    if (arr[j] < pivot) {
      i++;
      [arr[i], arr[j]] = [arr[j], arr[i]]; // swap to left side
    }
  }

  // Place pivot in its correct position
  [arr[i + 1], arr[high]] = [arr[high], arr[i + 1]];
  return i + 1;
}
```

**Complexity:** Time O(n log n) average, O(n^2) worst case (already sorted with bad pivot), Space O(log n) call stack.

**Edge Cases:** Already sorted (worst case for naive pivot), all same elements.

---

### 38. Find Kth Largest Element

**Problem:** Find the kth largest element in an unsorted array.

**Example:**
- Input: `nums = [3, 2, 1, 5, 6, 4], k = 2`
- Output: `5`

**Intuition:** You could sort and pick the kth from the end. But a better approach uses QuickSelect (partition like QuickSort, but only recurse into the half that contains the kth element). For interviews, sorting is usually accepted.

**Dry Run:**
```
[3, 2, 1, 5, 6, 4], k = 2
 Sort: [1, 2, 3, 4, 5, 6]
 kth largest = arr[n - k] = arr[4] = 5
```

**Solution:**

```javascript
// Approach 1: Sort (simple and clean for interviews)
function findKthLargest(nums, k) {
  nums.sort((a, b) => a - b);
  return nums[nums.length - k];
}

// Approach 2: QuickSelect (O(n) average)
function findKthLargestQS(nums, k) {
  const target = nums.length - k; // convert to index in sorted array
  return quickSelect(nums, 0, nums.length - 1, target);
}

function quickSelect(arr, low, high, target) {
  const pivotIdx = partition(arr, low, high);

  if (pivotIdx === target) return arr[pivotIdx];
  else if (pivotIdx < target) return quickSelect(arr, pivotIdx + 1, high, target);
  else return quickSelect(arr, low, pivotIdx - 1, target);
}

// Uses the same partition function from QuickSort above
```

**Complexity:** Sort approach: Time O(n log n). QuickSelect: Time O(n) average, O(n^2) worst. Space O(1) / O(log n).

**Edge Cases:** k = 1 (max), k = n (min), duplicates.

---

### 39. Sort Characters by Frequency

**Problem:** Sort a string by the frequency of characters in descending order.

**Example:**
- Input: `"tree"`
- Output: `"eert"` or `"eetr"` (e appears twice)

**Intuition:** Count the frequency of each character, sort by frequency, then build the result string.

**Dry Run:**
```
"tree"
 freq: {t:1, r:1, e:2}
 Sort by freq descending: e(2), t(1), r(1)
 Build: "ee" + "t" + "r" = "eetr"
```

**Solution:**

```javascript
function frequencySort(s) {
  const freq = {};

  // Count frequencies
  for (const char of s) {
    freq[char] = (freq[char] || 0) + 1;
  }

  // Sort characters by frequency (descending)
  const sorted = Object.entries(freq).sort((a, b) => b[1] - a[1]);

  // Build result
  let result = "";
  for (const [char, count] of sorted) {
    result += char.repeat(count);
  }

  return result;
}
```

**Complexity:** Time O(n log n), Space O(n).

**Edge Cases:** All characters same frequency, single character, empty string.

---

### 40. Find Peak Element

**Problem:** A peak element is greater than its neighbors. Find any peak element's index.

**Example:**
- Input: `[1, 2, 3, 1]`
- Output: `2` (because nums[2] = 3 is a peak)

**Intuition:** Use binary search. If the middle element is smaller than its right neighbor, there must be a peak to the right (because the array eventually drops or ends). If it is smaller than the left neighbor, there must be a peak to the left. This gives O(log n).

**Dry Run:**
```
[1, 2, 3, 1]
 left=0, right=3, mid=1: arr[1]=2 < arr[2]=3 -> left=2
 left=2, right=3, mid=2: arr[2]=3 > arr[3]=1 -> right=2
 left=2, right=2 -> return 2
```

**Solution:**

```javascript
function findPeakElement(nums) {
  let left = 0, right = nums.length - 1;

  while (left < right) {
    const mid = Math.floor((left + right) / 2);

    if (nums[mid] < nums[mid + 1]) {
      left = mid + 1;   // peak is to the right
    } else {
      right = mid;       // peak is at mid or to the left
    }
  }

  return left; // left == right, that's the peak
}
```

**Complexity:** Time O(log n), Space O(1).

**Edge Cases:** Single element (it is the peak), peak at first or last index.

---

## Section 5: Linked List Problems

Linked lists test your ability to work with pointers and handle edge cases carefully. Always draw out the pointer movements.

---

### 41. Reverse a Linked List

**Problem:** Reverse a singly linked list.

**Example:**
- Input: `1 -> 2 -> 3 -> 4 -> 5`
- Output: `5 -> 4 -> 3 -> 2 -> 1`

**Intuition:** Walk through the list and for each node, point its `next` to the previous node instead of the next one. You need three pointers: prev, current, and next (to save the next node before you overwrite the link).

**Dry Run:**
```
1 -> 2 -> 3 -> 4 -> 5
 prev=null, curr=1
 Step 1: next=2, curr.next=null, prev=1, curr=2  (null <- 1  2 -> 3 -> 4 -> 5)
 Step 2: next=3, curr.next=1, prev=2, curr=3     (null <- 1 <- 2  3 -> 4 -> 5)
 Step 3: next=4, curr.next=2, prev=3, curr=4     (null <- 1 <- 2 <- 3  4 -> 5)
 Step 4: next=5, curr.next=3, prev=4, curr=5     (null <- 1 <- 2 <- 3 <- 4  5)
 Step 5: next=null, curr.next=4, prev=5, curr=null
 Return prev (node 5)
```

**Solution:**

```javascript
class ListNode {
  constructor(val, next = null) {
    this.val = val;
    this.next = next;
  }
}

function reverseList(head) {
  let prev = null;
  let curr = head;

  while (curr !== null) {
    const next = curr.next;  // save next node
    curr.next = prev;        // reverse the link
    prev = curr;             // advance prev
    curr = next;             // advance curr
  }

  return prev; // new head
}
```

**Complexity:** Time O(n), Space O(1).

**Edge Cases:** Empty list, single node, two nodes.

---

### 42. Detect a Cycle in Linked List (Floyd's)

**Problem:** Determine if a linked list has a cycle.

**Example:**
- Input: `1 -> 2 -> 3 -> 4 -> 2` (node 4 points back to node 2)
- Output: `true`

**Intuition:** Use two pointers: slow (moves 1 step) and fast (moves 2 steps). If there is a cycle, the fast pointer will eventually catch up to the slow pointer inside the cycle. If there is no cycle, the fast pointer will reach the end.

**Dry Run:**
```
1 -> 2 -> 3 -> 4 -> (back to 2)
 slow=1, fast=1
 Step 1: slow=2, fast=3
 Step 2: slow=3, fast=2 (went 4 -> 2)
 Step 3: slow=4, fast=4 -> they meet! Cycle detected.
```

**Solution:**

```javascript
function hasCycle(head) {
  let slow = head;
  let fast = head;

  while (fast !== null && fast.next !== null) {
    slow = slow.next;       // 1 step
    fast = fast.next.next;  // 2 steps

    if (slow === fast) return true; // they met in the cycle
  }

  return false; // fast reached end, no cycle
}
```

**Complexity:** Time O(n), Space O(1).

**Edge Cases:** Empty list, single node, no cycle.

---

### 43. Find Middle of Linked List

**Problem:** Find the middle node of a linked list.

**Example:**
- Input: `1 -> 2 -> 3 -> 4 -> 5`
- Output: `3` (middle node)

**Intuition:** Use slow and fast pointers. Slow moves 1 step, fast moves 2 steps. When fast reaches the end, slow is at the middle.

**Dry Run:**
```
1 -> 2 -> 3 -> 4 -> 5
 slow=1, fast=1
 Step 1: slow=2, fast=3
 Step 2: slow=3, fast=5
 fast.next is null -> stop. Slow is at 3.
```

**Solution:**

```javascript
function middleNode(head) {
  let slow = head;
  let fast = head;

  while (fast !== null && fast.next !== null) {
    slow = slow.next;
    fast = fast.next.next;
  }

  return slow;
}
```

**Complexity:** Time O(n), Space O(1).

**Edge Cases:** Single node, two nodes (returns second), even vs odd length.

---

### 44. Merge Two Sorted Linked Lists

**Problem:** Merge two sorted linked lists into one sorted list.

**Example:**
- Input: `1 -> 3 -> 5` and `2 -> 4 -> 6`
- Output: `1 -> 2 -> 3 -> 4 -> 5 -> 6`

**Intuition:** Use a dummy node as the starting point. Compare the heads of both lists, attach the smaller one to the result, and advance that list's pointer.

**Dry Run:**
```
L1: 1 -> 3 -> 5, L2: 2 -> 4 -> 6
 dummy -> ?
 1 < 2 -> attach 1. dummy -> 1
 3 > 2 -> attach 2. dummy -> 1 -> 2
 3 < 4 -> attach 3. dummy -> 1 -> 2 -> 3
 5 > 4 -> attach 4. dummy -> 1 -> 2 -> 3 -> 4
 5 < 6 -> attach 5. dummy -> 1 -> 2 -> 3 -> 4 -> 5
 L1 done, attach rest of L2: -> 6
```

**Solution:**

```javascript
function mergeTwoLists(l1, l2) {
  const dummy = new ListNode(0);
  let current = dummy;

  while (l1 !== null && l2 !== null) {
    if (l1.val <= l2.val) {
      current.next = l1;
      l1 = l1.next;
    } else {
      current.next = l2;
      l2 = l2.next;
    }
    current = current.next;
  }

  // Attach remaining nodes
  current.next = l1 || l2;

  return dummy.next;
}
```

**Complexity:** Time O(n + m), Space O(1).

**Edge Cases:** One or both lists empty, lists of different lengths.

---

### 45. Remove Nth Node from End

**Problem:** Remove the nth node from the end of a linked list.

**Example:**
- Input: `1 -> 2 -> 3 -> 4 -> 5, n = 2`
- Output: `1 -> 2 -> 3 -> 5` (removed node 4)

**Intuition:** Use two pointers with a gap of n between them. Move the fast pointer n steps ahead. Then move both pointers together until fast reaches the end. The slow pointer will be right before the node to remove.

**Dry Run:**
```
1 -> 2 -> 3 -> 4 -> 5, n = 2
 dummy -> 1 -> 2 -> 3 -> 4 -> 5
 fast starts at dummy, move n+1 steps: fast at node 3
 Move both: slow=1, fast=4 | slow=2, fast=5 | slow=3, fast=null
 slow.next = slow.next.next -> skip node 4
 Result: 1 -> 2 -> 3 -> 5
```

**Solution:**

```javascript
function removeNthFromEnd(head, n) {
  const dummy = new ListNode(0);
  dummy.next = head;
  let fast = dummy;
  let slow = dummy;

  // Move fast n+1 steps ahead
  for (let i = 0; i <= n; i++) {
    fast = fast.next;
  }

  // Move both until fast reaches end
  while (fast !== null) {
    slow = slow.next;
    fast = fast.next;
  }

  // Skip the target node
  slow.next = slow.next.next;

  return dummy.next;
}
```

**Complexity:** Time O(n), Space O(1).

**Edge Cases:** Remove the head node (n = length), single node list.

---

### 46. Check if Linked List is a Palindrome

**Problem:** Check if a linked list is a palindrome.

**Example:**
- Input: `1 -> 2 -> 2 -> 1`
- Output: `true`

**Intuition:** Find the middle of the list, reverse the second half, then compare both halves. If all nodes match, it is a palindrome.

**Dry Run:**
```
1 -> 2 -> 2 -> 1
 Middle: node 2 (first 2)
 Reverse second half: 1 -> 2   2 <- 1 becomes 1 -> 2 and 1 -> 2
 Compare: 1==1, 2==2 -> palindrome!
```

**Solution:**

```javascript
function isPalindromeList(head) {
  if (!head || !head.next) return true;

  // Find middle
  let slow = head, fast = head;
  while (fast.next && fast.next.next) {
    slow = slow.next;
    fast = fast.next.next;
  }

  // Reverse second half
  let secondHalf = reverseList(slow.next);

  // Compare both halves
  let firstHalf = head;
  while (secondHalf !== null) {
    if (firstHalf.val !== secondHalf.val) return false;
    firstHalf = firstHalf.next;
    secondHalf = secondHalf.next;
  }

  return true;
}
```

**Complexity:** Time O(n), Space O(1).

**Edge Cases:** Single node (true), two nodes, odd-length list.

---

### 47. Intersection Point of Two Linked Lists

**Problem:** Find the node where two linked lists intersect.

**Example:**
- Input: List A: `1 -> 3 -> 5 -> 7 -> 9`, List B: `2 -> 4 -> 5 -> 7 -> 9` (intersect at node 5)
- Output: Node with value 5

**Intuition:** Start two pointers at the heads of both lists. When a pointer reaches the end, redirect it to the head of the other list. If they intersect, they will meet at the intersection node. If not, they will both reach null.

**Dry Run:**
```
A: 1 -> 3 -> 5 -> 7 -> 9
B: 2 -> 4 -> 5 -> 7 -> 9
 pA: 1, 3, 5, 7, 9, null -> switch to B: 2, 4, 5
 pB: 2, 4, 5, 7, 9, null -> switch to A: 1, 3, 5
 Both reach 5 at the same time -> intersection!
```

**Solution:**

```javascript
function getIntersectionNode(headA, headB) {
  let pA = headA;
  let pB = headB;

  while (pA !== pB) {
    pA = pA === null ? headB : pA.next;
    pB = pB === null ? headA : pB.next;
  }

  return pA; // either intersection node or null
}
```

**Complexity:** Time O(n + m), Space O(1).

**Edge Cases:** No intersection, one list is empty, lists of equal length.

---

### 48. Remove Duplicates from Sorted Linked List

**Problem:** Remove duplicates from a sorted linked list so each element appears only once.

**Example:**
- Input: `1 -> 1 -> 2 -> 3 -> 3`
- Output: `1 -> 2 -> 3`

**Intuition:** Since the list is sorted, duplicates are adjacent. Walk through the list: if the current node's value equals the next node's value, skip the next node.

**Dry Run:**
```
1 -> 1 -> 2 -> 3 -> 3
 curr=1: next is also 1 -> skip. 1 -> 2 -> 3 -> 3
 curr=1: next is 2 -> move. curr=2
 curr=2: next is 3 -> move. curr=3
 curr=3: next is also 3 -> skip. 1 -> 2 -> 3
 curr=3: next is null -> done
```

**Solution:**

```javascript
function deleteDuplicates(head) {
  let current = head;

  while (current !== null && current.next !== null) {
    if (current.val === current.next.val) {
      current.next = current.next.next; // skip duplicate
    } else {
      current = current.next;
    }
  }

  return head;
}
```

**Complexity:** Time O(n), Space O(1).

**Edge Cases:** Empty list, all duplicates, no duplicates.

---

## Section 6: Stack & Queue Problems

Stacks and queues are deceptively simple data structures that show up in many clever ways.

---

### 49. Implement Stack using Array

**Problem:** Implement a stack with push, pop, peek, and isEmpty operations.

**Example:**
```
push(1), push(2), push(3)
peek() -> 3
pop() -> 3
peek() -> 2
```

**Intuition:** A stack is Last In, First Out (LIFO). An array naturally supports this: push to the end, pop from the end.

**Solution:**

```javascript
class Stack {
  constructor() {
    this.items = [];
  }

  push(val) {
    this.items.push(val);
  }

  pop() {
    if (this.isEmpty()) return null;
    return this.items.pop();
  }

  peek() {
    if (this.isEmpty()) return null;
    return this.items[this.items.length - 1];
  }

  isEmpty() {
    return this.items.length === 0;
  }

  size() {
    return this.items.length;
  }
}
```

**Complexity:** All operations O(1).

**Edge Cases:** Pop from empty stack, peek on empty stack.

---

### 50. Implement Queue using Array

**Problem:** Implement a queue with enqueue, dequeue, front, and isEmpty operations.

**Example:**
```
enqueue(1), enqueue(2), enqueue(3)
front() -> 1
dequeue() -> 1
front() -> 2
```

**Intuition:** A queue is First In, First Out (FIFO). Push to the back, remove from the front. Note: shift() on arrays is O(n). For interviews, this is usually fine, but mention it.

**Solution:**

```javascript
class Queue {
  constructor() {
    this.items = [];
  }

  enqueue(val) {
    this.items.push(val);
  }

  dequeue() {
    if (this.isEmpty()) return null;
    return this.items.shift(); // O(n) - mention this in interview
  }

  front() {
    if (this.isEmpty()) return null;
    return this.items[0];
  }

  isEmpty() {
    return this.items.length === 0;
  }

  size() {
    return this.items.length;
  }
}
```

**Complexity:** Enqueue O(1), Dequeue O(n) with shift. For O(1) dequeue, use a linked list or object-based queue.

**Edge Cases:** Dequeue from empty queue.

---

### 51. Next Greater Element

**Problem:** For each element in an array, find the next element to its right that is greater. If none exists, output -1.

**Example:**
- Input: `[4, 5, 2, 25]`
- Output: `[5, 25, 25, -1]`

**Intuition:** Use a monotonic stack. Walk through the array from right to left. The stack keeps track of elements that could be the "next greater" for future elements. Pop elements from the stack that are smaller than or equal to the current element (they can never be the answer for anything to the left).

**Dry Run:**
```
[4, 5, 2, 25], stack = []
 i=3 (25): stack empty -> result[3] = -1. Push 25. stack=[25]
 i=2 (2): top=25 > 2 -> result[2] = 25. Push 2. stack=[25, 2]
 i=1 (5): top=2 <= 5, pop. top=25 > 5 -> result[1] = 25. Push 5. stack=[25, 5]
 i=0 (4): top=5 > 4 -> result[0] = 5. Push 4. stack=[25, 5, 4]
 Result: [5, 25, 25, -1]
```

**Solution:**

```javascript
function nextGreaterElement(arr) {
  const result = new Array(arr.length).fill(-1);
  const stack = []; // stores values

  for (let i = arr.length - 1; i >= 0; i--) {
    // Remove elements smaller than current
    while (stack.length > 0 && stack[stack.length - 1] <= arr[i]) {
      stack.pop();
    }

    // If stack is not empty, top is the next greater element
    if (stack.length > 0) {
      result[i] = stack[stack.length - 1];
    }

    stack.push(arr[i]);
  }

  return result;
}
```

**Complexity:** Time O(n), Space O(n).

**Edge Cases:** Strictly decreasing array (all -1), strictly increasing (each next element), single element.

---

### 52. Min Stack (Get Minimum in O(1))

**Problem:** Design a stack that supports push, pop, top, and retrieving the minimum element, all in O(1) time.

**Example:**
```
push(-2), push(0), push(-3)
getMin() -> -3
pop()
top() -> 0
getMin() -> -2
```

**Intuition:** Use two stacks: one for the actual values and one to track the minimum at each level. Every time you push, also push the current minimum onto the min stack.

**Solution:**

```javascript
class MinStack {
  constructor() {
    this.stack = [];
    this.minStack = []; // tracks min at each level
  }

  push(val) {
    this.stack.push(val);
    // Push the minimum of val and current min
    const currentMin = this.minStack.length === 0
      ? val
      : Math.min(val, this.minStack[this.minStack.length - 1]);
    this.minStack.push(currentMin);
  }

  pop() {
    this.stack.pop();
    this.minStack.pop();
  }

  top() {
    return this.stack[this.stack.length - 1];
  }

  getMin() {
    return this.minStack[this.minStack.length - 1];
  }
}
```

**Complexity:** All operations O(1), Space O(n).

**Edge Cases:** Pop until empty, duplicate minimums.

---

### 53. Evaluate Reverse Polish Notation

**Problem:** Evaluate an expression given in Reverse Polish Notation (postfix). Valid operators are +, -, *, /.

**Example:**
- Input: `["2", "1", "+", "3", "*"]`
- Output: `9` ((2 + 1) * 3 = 9)

**Intuition:** Use a stack. When you see a number, push it. When you see an operator, pop two numbers, apply the operator, and push the result back.

**Dry Run:**
```
["2", "1", "+", "3", "*"]
 "2" -> push 2. stack=[2]
 "1" -> push 1. stack=[2, 1]
 "+" -> pop 1 and 2, compute 2+1=3, push 3. stack=[3]
 "3" -> push 3. stack=[3, 3]
 "*" -> pop 3 and 3, compute 3*3=9, push 9. stack=[9]
 Result: 9
```

**Solution:**

```javascript
function evalRPN(tokens) {
  const stack = [];

  for (const token of tokens) {
    if (["+", "-", "*", "/"].includes(token)) {
      const b = stack.pop(); // second operand (popped first)
      const a = stack.pop(); // first operand

      switch (token) {
        case "+": stack.push(a + b); break;
        case "-": stack.push(a - b); break;
        case "*": stack.push(a * b); break;
        case "/": stack.push(Math.trunc(a / b)); break; // truncate toward zero
      }
    } else {
      stack.push(Number(token));
    }
  }

  return stack[0];
}
```

**Complexity:** Time O(n), Space O(n).

**Edge Cases:** Division truncates toward zero (not floor), single number.

---

### 54. Implement Queue using Two Stacks

**Problem:** Implement a FIFO queue using only two stacks.

**Example:**
```
enqueue(1), enqueue(2)
dequeue() -> 1
enqueue(3)
dequeue() -> 2
```

**Intuition:** Use one stack for incoming elements and another for outgoing. When you need to dequeue and the outgoing stack is empty, pour all elements from the incoming stack into the outgoing stack (this reverses the order, giving FIFO behavior).

**Solution:**

```javascript
class QueueWithStacks {
  constructor() {
    this.inStack = [];  // for enqueue
    this.outStack = []; // for dequeue
  }

  enqueue(val) {
    this.inStack.push(val);
  }

  dequeue() {
    if (this.outStack.length === 0) {
      // Pour all from inStack to outStack
      while (this.inStack.length > 0) {
        this.outStack.push(this.inStack.pop());
      }
    }

    return this.outStack.pop() || null;
  }

  front() {
    if (this.outStack.length === 0) {
      while (this.inStack.length > 0) {
        this.outStack.push(this.inStack.pop());
      }
    }
    return this.outStack[this.outStack.length - 1] || null;
  }

  isEmpty() {
    return this.inStack.length === 0 && this.outStack.length === 0;
  }
}
```

**Complexity:** Enqueue O(1), Dequeue amortized O(1) (each element is moved at most once).

**Edge Cases:** Dequeue from empty queue, alternating enqueue and dequeue.

---

### 55. Daily Temperatures (Monotonic Stack)

**Problem:** Given daily temperatures, for each day, find how many days you have to wait until a warmer temperature. If no future day is warmer, output 0.

**Example:**
- Input: `[73, 74, 75, 71, 69, 72, 76, 73]`
- Output: `[1, 1, 4, 2, 1, 1, 0, 0]`

**Intuition:** Use a monotonic decreasing stack that stores indices. When you find a temperature warmer than the top of the stack, pop and calculate the difference in indices.

**Dry Run:**
```
[73, 74, 75, 71, 69, 72, 76, 73]
 i=0 (73): stack empty, push 0. stack=[0]
 i=1 (74): 74 > 73 -> pop 0, result[0]=1-0=1. Push 1. stack=[1]
 i=2 (75): 75 > 74 -> pop 1, result[1]=2-1=1. Push 2. stack=[2]
 i=3 (71): 71 < 75 -> push 3. stack=[2, 3]
 i=4 (69): 69 < 71 -> push 4. stack=[2, 3, 4]
 i=5 (72): 72 > 69 -> pop 4, result[4]=5-4=1. 72 > 71 -> pop 3, result[3]=5-3=2. Push 5. stack=[2, 5]
 i=6 (76): 76 > 72 -> pop 5, result[5]=6-5=1. 76 > 75 -> pop 2, result[2]=6-2=4. Push 6. stack=[6]
 i=7 (73): 73 < 76 -> push 7. stack=[6, 7]
 Remaining in stack: result[6]=0, result[7]=0
```

**Solution:**

```javascript
function dailyTemperatures(temperatures) {
  const result = new Array(temperatures.length).fill(0);
  const stack = []; // stores indices

  for (let i = 0; i < temperatures.length; i++) {
    while (stack.length > 0 && temperatures[i] > temperatures[stack[stack.length - 1]]) {
      const idx = stack.pop();
      result[idx] = i - idx;
    }
    stack.push(i);
  }

  return result;
}
```

**Complexity:** Time O(n), Space O(n).

**Edge Cases:** Always increasing (all 1s), always decreasing (all 0s), all same temperature.

---

### 56. Valid Parentheses Variation: Minimum Removals to Make Valid

**Problem:** Given a string with parentheses, find the minimum number of parentheses to remove to make it valid.

**Example:**
- Input: `"())(("`
- Output: `3`

**Intuition:** Use a counter approach. Walk through the string: increment a counter for `(`, decrement for `)`. If the counter goes negative, that means an unmatched `)`. At the end, the counter holds unmatched `(`. Total removals = unmatched open + unmatched close.

**Dry Run:**
```
"())(("
 ( -> open=1
 ) -> open=0
 ) -> open is 0, so unmatched close. close=1
 ( -> open=1
 ( -> open=2
 Result: open(2) + close(1) = 3
```

**Solution:**

```javascript
function minRemovalsToMakeValid(s) {
  let open = 0;   // unmatched opening brackets
  let close = 0;  // unmatched closing brackets

  for (const char of s) {
    if (char === '(') {
      open++;
    } else if (char === ')') {
      if (open > 0) {
        open--;   // matched with an opening bracket
      } else {
        close++;  // unmatched closing bracket
      }
    }
  }

  return open + close;
}
```

**Complexity:** Time O(n), Space O(1).

**Edge Cases:** Already valid (returns 0), all opening, all closing, empty string.

---

## Section 7: Recursion & Backtracking

Recursion is about breaking a problem into smaller versions of itself. Backtracking is recursion with the added idea of "undo the last choice and try a different one."

---

### 57. Fibonacci Number (Recursive + Memoized)

**Problem:** Return the nth Fibonacci number (0, 1, 1, 2, 3, 5, 8, 13, ...).

**Example:**
- Input: `n = 6`
- Output: `8`

**Intuition:** Fib(n) = Fib(n-1) + Fib(n-2). Pure recursion recalculates the same values over and over. Memoization stores results so each subproblem is solved only once.

**Dry Run:**
```
fib(6) = fib(5) + fib(4)
       = (fib(4) + fib(3)) + (fib(3) + fib(2))
       ...without memoization this tree explodes
       With memo: each fib(k) computed once
 fib(0)=0, fib(1)=1, fib(2)=1, fib(3)=2, fib(4)=3, fib(5)=5, fib(6)=8
```

**Solution:**

```javascript
// Naive recursive (O(2^n) - don't use for large n)
function fibNaive(n) {
  if (n <= 1) return n;
  return fibNaive(n - 1) + fibNaive(n - 2);
}

// Memoized recursive (O(n))
function fib(n, memo = {}) {
  if (n <= 1) return n;
  if (memo[n]) return memo[n];

  memo[n] = fib(n - 1, memo) + fib(n - 2, memo);
  return memo[n];
}

// Iterative (O(n), O(1) space - best for interviews)
function fibIterative(n) {
  if (n <= 1) return n;
  let a = 0, b = 1;

  for (let i = 2; i <= n; i++) {
    [a, b] = [b, a + b];
  }

  return b;
}
```

**Complexity:** Naive O(2^n), Memoized O(n) time O(n) space, Iterative O(n) time O(1) space.

**Edge Cases:** n = 0 (returns 0), n = 1 (returns 1).

---

### 58. Power of a Number (Recursive)

**Problem:** Calculate x raised to the power n.

**Example:**
- Input: `x = 2, n = 10`
- Output: `1024`

**Intuition:** Instead of multiplying x by itself n times (O(n)), use the fact that x^n = (x^(n/2))^2. If n is odd, multiply by x once more. This gives O(log n).

**Dry Run:**
```
pow(2, 10)
 = pow(2, 5)^2
 = (pow(2, 2)^2 * 2)^2
 = ((pow(2, 1)^2)^2 * 2)^2
 = ((2)^2)^2 * 2)^2
 = (4^2 * 2)^2
 = (16 * 2)^2
 = 32^2
 = 1024
```

**Solution:**

```javascript
function power(x, n) {
  if (n === 0) return 1;

  // Handle negative exponents
  if (n < 0) {
    x = 1 / x;
    n = -n;
  }

  if (n % 2 === 0) {
    const half = power(x, n / 2);
    return half * half;
  } else {
    return x * power(x, n - 1);
  }
}
```

**Complexity:** Time O(log n), Space O(log n) call stack.

**Edge Cases:** n = 0 (returns 1), negative exponent, x = 0.

---

### 59. Generate All Subsets of an Array

**Problem:** Given an array of unique integers, return all possible subsets (the power set).

**Example:**
- Input: `[1, 2, 3]`
- Output: `[[], [1], [2], [3], [1,2], [1,3], [2,3], [1,2,3]]`

**Intuition:** For each element, you have two choices: include it or exclude it. Recurse with both choices. When you have processed all elements, the current subset is one result.

**Dry Run:**
```
[1, 2, 3]
 Start with []
   Include 1: [1]
     Include 2: [1,2]
       Include 3: [1,2,3] -> add
       Exclude 3: [1,2] -> add
     Exclude 2: [1]
       Include 3: [1,3] -> add
       Exclude 3: [1] -> add
   Exclude 1: []
     ...similar branching...
```

**Solution:**

```javascript
function subsets(nums) {
  const result = [];

  function backtrack(index, current) {
    if (index === nums.length) {
      result.push([...current]); // add a copy
      return;
    }

    // Include nums[index]
    current.push(nums[index]);
    backtrack(index + 1, current);

    // Exclude nums[index] (backtrack)
    current.pop();
    backtrack(index + 1, current);
  }

  backtrack(0, []);
  return result;
}
```

**Complexity:** Time O(2^n), Space O(n) for recursion depth (excluding output).

**Edge Cases:** Empty array (returns [[]]), single element.

---

### 60. Generate All Permutations

**Problem:** Given an array of unique integers, return all possible permutations.

**Example:**
- Input: `[1, 2, 3]`
- Output: `[[1,2,3], [1,3,2], [2,1,3], [2,3,1], [3,1,2], [3,2,1]]`

**Intuition:** At each position, try placing each unused element. Use a "used" tracker to know which elements are available. When the current permutation is full length, add it to results.

**Dry Run:**
```
[1, 2, 3]
 Place at pos 0: try 1 -> [1]
   Place at pos 1: try 2 -> [1,2]
     Place at pos 2: try 3 -> [1,2,3] -> add!
   Back, try 3 -> [1,3]
     Place at pos 2: try 2 -> [1,3,2] -> add!
 Back, try 2 -> [2]
   ...and so on
```

**Solution:**

```javascript
function permutations(nums) {
  const result = [];

  function backtrack(current, used) {
    if (current.length === nums.length) {
      result.push([...current]);
      return;
    }

    for (let i = 0; i < nums.length; i++) {
      if (used[i]) continue; // skip already used

      current.push(nums[i]);
      used[i] = true;

      backtrack(current, used);

      current.pop();       // backtrack
      used[i] = false;
    }
  }

  backtrack([], new Array(nums.length).fill(false));
  return result;
}
```

**Complexity:** Time O(n! * n), Space O(n).

**Edge Cases:** Single element, two elements.

---

### 61. Tower of Hanoi

**Problem:** Move n disks from source peg to destination peg using an auxiliary peg. Only one disk can be moved at a time. A larger disk cannot be placed on a smaller one.

**Example:**
- Input: `n = 3, from = 'A', to = 'C', aux = 'B'`
- Output: List of moves

**Intuition:** To move n disks from A to C: (1) move n-1 disks from A to B (using C as auxiliary), (2) move the largest disk from A to C, (3) move n-1 disks from B to C (using A as auxiliary).

**Dry Run:**
```
n=3: A -> C
 Move 2 disks A -> B (using C)
   Move 1 disk A -> C: "A -> C"
   Move disk A -> B: "A -> B"
   Move 1 disk C -> B: "C -> B"
 Move disk A -> C: "A -> C"
 Move 2 disks B -> C (using A)
   Move 1 disk B -> A: "B -> A"
   Move disk B -> C: "B -> C"
   Move 1 disk A -> C: "A -> C"
```

**Solution:**

```javascript
function towerOfHanoi(n, from = 'A', to = 'C', aux = 'B') {
  if (n === 1) {
    console.log(`Move disk 1 from ${from} to ${to}`);
    return;
  }

  // Move n-1 disks from source to auxiliary
  towerOfHanoi(n - 1, from, aux, to);

  // Move the nth (largest) disk to destination
  console.log(`Move disk ${n} from ${from} to ${to}`);

  // Move n-1 disks from auxiliary to destination
  towerOfHanoi(n - 1, aux, to, from);
}
```

**Complexity:** Time O(2^n), Space O(n) call stack.

**Edge Cases:** n = 1 (single move), n = 0 (no moves).

---

### 62. Combination Sum

**Problem:** Given an array of distinct integers and a target, find all unique combinations that sum to the target. The same number may be used unlimited times.

**Example:**
- Input: `candidates = [2, 3, 6, 7], target = 7`
- Output: `[[2, 2, 3], [7]]`

**Intuition:** Use backtracking. At each step, you can either use the current candidate again or move to the next candidate. If the remaining target reaches 0, you found a valid combination. If it goes negative, backtrack.

**Dry Run:**
```
candidates = [2, 3, 6, 7], target = 7
 Start with [], remaining = 7
   Pick 2 -> [2], remaining = 5
     Pick 2 -> [2,2], remaining = 3
       Pick 2 -> [2,2,2], remaining = 1
         Pick 2 -> remaining = -1 -> backtrack
         Pick 3 -> remaining = -2 -> backtrack
       Pick 3 -> [2,2,3], remaining = 0 -> add!
     Pick 3 -> [2,3], remaining = 2
       ...no valid combinations...
   Pick 3 -> [3], remaining = 4
     ...no valid combinations reaching 0...
   Pick 7 -> [7], remaining = 0 -> add!
```

**Solution:**

```javascript
function combinationSum(candidates, target) {
  const result = [];

  function backtrack(start, current, remaining) {
    if (remaining === 0) {
      result.push([...current]);
      return;
    }
    if (remaining < 0) return;

    for (let i = start; i < candidates.length; i++) {
      current.push(candidates[i]);
      // Use i (not i+1) because we can reuse same element
      backtrack(i, current, remaining - candidates[i]);
      current.pop(); // backtrack
    }
  }

  backtrack(0, [], target);
  return result;
}
```

**Complexity:** Time O(n^(target/min)), Space O(target/min) recursion depth.

**Edge Cases:** Target is one of the candidates, no valid combinations, large target.

---

### 63. Letter Combinations of a Phone Number

**Problem:** Given a string of digits 2-9, return all possible letter combinations the number could represent (like old phone keypads).

**Example:**
- Input: `"23"`
- Output: `["ad", "ae", "af", "bd", "be", "bf", "cd", "ce", "cf"]`

**Intuition:** Each digit maps to 3-4 letters. For each digit, try each letter and recurse to the next digit. When you have processed all digits, add the combination.

**Dry Run:**
```
"23", map: 2->"abc", 3->"def"
 digit 2: try a
   digit 3: try d -> "ad", try e -> "ae", try f -> "af"
 digit 2: try b
   digit 3: try d -> "bd", try e -> "be", try f -> "bf"
 digit 2: try c
   digit 3: try d -> "cd", try e -> "ce", try f -> "cf"
```

**Solution:**

```javascript
function letterCombinations(digits) {
  if (digits.length === 0) return [];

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

  backtrack(0, "");
  return result;
}
```

**Complexity:** Time O(4^n) where n is number of digits, Space O(n).

**Edge Cases:** Empty input, single digit, digits with 4 letters (7, 9).

---

### 64. Rat in a Maze (Basic Backtracking)

**Problem:** Given an NxN grid where 1 means open and 0 means blocked, find a path from top-left (0,0) to bottom-right (N-1, N-1). You can move Down or Right.

**Example:**
- Input:
```
[
  [1, 0, 0, 0],
  [1, 1, 0, 1],
  [0, 1, 0, 0],
  [1, 1, 1, 1]
]
```
- Output: A valid path exists (e.g., Down, Down-Right, Down-Right, Right, Right-Down)

**Intuition:** Try to move Down or Right from the current cell. If you hit a wall or go out of bounds, backtrack and try the other direction. Mark visited cells to avoid revisiting.

**Solution:**

```javascript
function ratInMaze(maze) {
  const n = maze.length;
  const path = [];
  const visited = Array.from({ length: n }, () => Array(n).fill(false));

  function solve(row, col) {
    // Reached destination
    if (row === n - 1 && col === n - 1) {
      path.push([row, col]);
      return true;
    }

    // Check bounds and validity
    if (row < 0 || col < 0 || row >= n || col >= n) return false;
    if (maze[row][col] === 0 || visited[row][col]) return false;

    // Mark as visited and add to path
    visited[row][col] = true;
    path.push([row, col]);

    // Try Down and Right
    if (solve(row + 1, col)) return true;
    if (solve(row, col + 1)) return true;

    // Backtrack
    path.pop();
    visited[row][col] = false;
    return false;
  }

  if (solve(0, 0)) return path;
  return []; // no path found
}
```

**Complexity:** Time O(2^(n^2)) worst case, Space O(n^2).

**Edge Cases:** Start or end is blocked, 1x1 maze, no valid path.

---

## Section 8: Tree Problems

Tree questions test your comfort with recursion and different traversal strategies. Draw the tree when solving these.

---

### 65. Maximum Depth of Binary Tree

**Problem:** Find the maximum depth (height) of a binary tree.

**Example:**
```
    3
   / \
  9  20
     / \
    15   7
```
- Output: `3`

**Intuition:** The depth of a tree is 1 + the maximum depth of its left or right subtree. Recursion makes this simple: for each node, ask both children "how deep are you?" and take the max.

**Dry Run:**
```
 Node 3: max(depth(9), depth(20)) + 1
   Node 9: leaf -> depth = 1
   Node 20: max(depth(15), depth(7)) + 1
     Node 15: leaf -> 1
     Node 7: leaf -> 1
   depth(20) = max(1, 1) + 1 = 2
 depth(3) = max(1, 2) + 1 = 3
```

**Solution:**

```javascript
class TreeNode {
  constructor(val, left = null, right = null) {
    this.val = val;
    this.left = left;
    this.right = right;
  }
}

function maxDepth(root) {
  if (root === null) return 0;
  return 1 + Math.max(maxDepth(root.left), maxDepth(root.right));
}
```

**Complexity:** Time O(n), Space O(h) where h is height (O(n) worst case for skewed tree).

**Edge Cases:** Empty tree (0), single node (1), completely skewed tree.

---

### 66. Check if Two Trees are Identical

**Problem:** Given two binary trees, check if they are structurally identical and have the same node values.

**Example:**
```
Tree 1:    1       Tree 2:    1
          / \                / \
         2   3              2   3
```
- Output: `true`

**Intuition:** Two trees are identical if their roots have the same value AND their left subtrees are identical AND their right subtrees are identical.

**Solution:**

```javascript
function isSameTree(p, q) {
  // Both null -> identical
  if (p === null && q === null) return true;
  // One null, one not -> not identical
  if (p === null || q === null) return false;
  // Values different -> not identical
  if (p.val !== q.val) return false;

  // Check both subtrees
  return isSameTree(p.left, q.left) && isSameTree(p.right, q.right);
}
```

**Complexity:** Time O(n), Space O(h).

**Edge Cases:** Both empty (true), one empty (false), same structure different values.

---

### 67. Invert / Mirror a Binary Tree

**Problem:** Invert a binary tree (mirror it).

**Example:**
```
Input:       4            Output:      4
           / \                       / \
          2   7                     7   2
         / \ / \                   / \ / \
        1  3 6  9                 9  6 3  1
```

**Intuition:** For each node, swap its left and right children, then recursively invert both subtrees.

**Solution:**

```javascript
function invertTree(root) {
  if (root === null) return null;

  // Swap left and right
  [root.left, root.right] = [root.right, root.left];

  // Recursively invert subtrees
  invertTree(root.left);
  invertTree(root.right);

  return root;
}
```

**Complexity:** Time O(n), Space O(h).

**Edge Cases:** Empty tree, single node, already symmetric.

---

### 68. Level Order Traversal (BFS)

**Problem:** Return the values of a binary tree level by level.

**Example:**
```
    3
   / \
  9  20
     / \
    15   7
```
- Output: `[[3], [9, 20], [15, 7]]`

**Intuition:** Use a queue (BFS). Start with the root. Process all nodes at the current level, adding their children to the queue for the next level.

**Dry Run:**
```
 Queue: [3]
 Level 0: process 3 -> add 9, 20. Output: [3]
 Queue: [9, 20]
 Level 1: process 9 (no children), process 20 -> add 15, 7. Output: [9, 20]
 Queue: [15, 7]
 Level 2: process 15, 7 (no children). Output: [15, 7]
 Result: [[3], [9, 20], [15, 7]]
```

**Solution:**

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

**Complexity:** Time O(n), Space O(n).

**Edge Cases:** Empty tree, single node, skewed tree.

---

### 69. Check if a Tree is a BST

**Problem:** Validate whether a binary tree is a valid Binary Search Tree.

**Example:**
```
Valid BST:     2        Invalid:     5
              / \                   / \
             1   3                 1   4
                                     / \
                                    3   6
```

**Intuition:** A BST requires that every node's value is within a valid range. The root can be anything, but the left child must be less than the parent, and the right child must be greater. Pass down the allowed min and max range as you recurse.

**Solution:**

```javascript
function isValidBST(root, min = -Infinity, max = Infinity) {
  if (root === null) return true;

  // Current node must be within (min, max)
  if (root.val <= min || root.val >= max) return false;

  // Left subtree: max becomes current val
  // Right subtree: min becomes current val
  return isValidBST(root.left, min, root.val) &&
         isValidBST(root.right, root.val, max);
}
```

**Complexity:** Time O(n), Space O(h).

**Edge Cases:** Empty tree (true), single node (true), duplicate values.

---

### 70. Lowest Common Ancestor

**Problem:** Find the lowest common ancestor (LCA) of two nodes in a binary tree.

**Example:**
```
        3
       / \
      5   1
     / \ / \
    6  2 0  8
```
- LCA of 5 and 1 = 3
- LCA of 5 and 4 = 5

**Intuition:** If the current node is one of the targets, it is the LCA (or an ancestor of the LCA). Search left and right subtrees. If both return non-null, the current node is the LCA. If only one side returns non-null, propagate that up.

**Solution:**

```javascript
function lowestCommonAncestor(root, p, q) {
  if (root === null) return null;

  // If current node is one of the targets
  if (root === p || root === q) return root;

  const left = lowestCommonAncestor(root.left, p, q);
  const right = lowestCommonAncestor(root.right, p, q);

  // If both sides found something, current node is LCA
  if (left !== null && right !== null) return root;

  // Otherwise, return whichever side found something
  return left !== null ? left : right;
}
```

**Complexity:** Time O(n), Space O(h).

**Edge Cases:** One node is ancestor of the other, nodes at same level, root is one of the targets.

---

### 71. Diameter of Binary Tree

**Problem:** Find the diameter (longest path between any two nodes) of a binary tree. The path does not need to pass through the root.

**Example:**
```
        1
       / \
      2   3
     / \
    4   5
```
- Output: `3` (path: 4 -> 2 -> 1 -> 3 or 5 -> 2 -> 1 -> 3)

**Intuition:** At each node, the longest path passing through it equals the height of its left subtree + height of its right subtree. Track the maximum across all nodes. Compute height recursively and update the diameter as a side effect.

**Solution:**

```javascript
function diameterOfBinaryTree(root) {
  let diameter = 0;

  function height(node) {
    if (node === null) return 0;

    const left = height(node.left);
    const right = height(node.right);

    // Update diameter: path through this node
    diameter = Math.max(diameter, left + right);

    // Return height of this subtree
    return 1 + Math.max(left, right);
  }

  height(root);
  return diameter;
}
```

**Complexity:** Time O(n), Space O(h).

**Edge Cases:** Empty tree (0), single node (0), linear tree.

---

### 72. Path Sum

**Problem:** Given a binary tree and a target sum, determine if there exists a root-to-leaf path where the sum of values equals the target.

**Example:**
```
        5
       / \
      4   8
     /   / \
    11  13   4
   / \        \
  7   2        1
```
- Target: `22`
- Output: `true` (path: 5 -> 4 -> 11 -> 2)

**Intuition:** At each node, subtract the node's value from the target. When you reach a leaf, check if the remaining target is 0.

**Solution:**

```javascript
function hasPathSum(root, targetSum) {
  if (root === null) return false;

  // If it's a leaf, check if remaining sum equals node value
  if (root.left === null && root.right === null) {
    return targetSum === root.val;
  }

  // Recurse with reduced target
  return hasPathSum(root.left, targetSum - root.val) ||
         hasPathSum(root.right, targetSum - root.val);
}
```

**Complexity:** Time O(n), Space O(h).

**Edge Cases:** Empty tree (false), single node equals target (true), negative values.

---

## Section 9: Dynamic Programming (Common Interview DP)

DP is about recognizing that a problem has overlapping subproblems and optimal substructure. Start with recursion, then add memoization or convert to bottom-up.

---

### 73. Climbing Stairs

**Problem:** You can climb 1 or 2 stairs at a time. How many distinct ways can you reach the nth stair?

**Example:**
- Input: `n = 4`
- Output: `5` (1+1+1+1, 1+1+2, 1+2+1, 2+1+1, 2+2)

**Intuition:** To reach stair n, you either came from stair n-1 (took 1 step) or stair n-2 (took 2 steps). So ways(n) = ways(n-1) + ways(n-2). This is just Fibonacci!

**Dry Run:**
```
 ways(1) = 1
 ways(2) = 2
 ways(3) = ways(2) + ways(1) = 3
 ways(4) = ways(3) + ways(2) = 5
```

**Solution:**

```javascript
function climbStairs(n) {
  if (n <= 2) return n;

  let a = 1, b = 2; // ways(1) and ways(2)

  for (let i = 3; i <= n; i++) {
    [a, b] = [b, a + b];
  }

  return b;
}
```

**Complexity:** Time O(n), Space O(1).

**Edge Cases:** n = 1 (1 way), n = 0 (1 way - already there).

---

### 74. House Robber

**Problem:** You are a robber. Each house has money. You cannot rob two adjacent houses. Find the maximum money you can rob.

**Example:**
- Input: `[2, 7, 9, 3, 1]`
- Output: `12` (rob houses 0, 2, 4: 2 + 9 + 1 = 12)

**Intuition:** At each house, you either rob it (and add its value to the best you could do skipping the previous house) or skip it (and take the best you could do including the previous house). dp[i] = max(dp[i-1], dp[i-2] + nums[i]).

**Dry Run:**
```
[2, 7, 9, 3, 1]
 dp[0] = 2
 dp[1] = max(2, 7) = 7
 dp[2] = max(7, 2+9) = 11
 dp[3] = max(11, 7+3) = 11
 dp[4] = max(11, 11+1) = 12
```

**Solution:**

```javascript
function rob(nums) {
  if (nums.length === 0) return 0;
  if (nums.length === 1) return nums[0];

  let prev2 = 0; // dp[i-2]
  let prev1 = 0; // dp[i-1]

  for (const num of nums) {
    const current = Math.max(prev1, prev2 + num);
    prev2 = prev1;
    prev1 = current;
  }

  return prev1;
}
```

**Complexity:** Time O(n), Space O(1).

**Edge Cases:** Single house, two houses, all same values.

---

### 75. Coin Change (Minimum Coins)

**Problem:** Given coins of different denominations and a total amount, find the fewest number of coins needed to make that amount. If impossible, return -1.

**Example:**
- Input: `coins = [1, 5, 10], amount = 12`
- Output: `3` (10 + 1 + 1)

**Intuition:** dp[i] = minimum coins needed to make amount i. For each amount, try every coin: dp[i] = min(dp[i], dp[i - coin] + 1). Build up from 0 to the target amount.

**Dry Run:**
```
coins = [1, 5, 10], amount = 12
 dp[0] = 0
 dp[1] = dp[0] + 1 = 1 (use coin 1)
 dp[2] = 2, dp[3] = 3, dp[4] = 4
 dp[5] = min(dp[4]+1, dp[0]+1) = 1 (use coin 5)
 dp[6] = 2, ..., dp[10] = min(dp[9]+1, dp[5]+1, dp[0]+1) = 1
 dp[11] = min(dp[10]+1, dp[6]+1, dp[1]+1) = 2
 dp[12] = min(dp[11]+1, dp[7]+1, dp[2]+1) = 3
```

**Solution:**

```javascript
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

**Complexity:** Time O(amount * coins.length), Space O(amount).

**Edge Cases:** Amount is 0 (returns 0), impossible to make amount, single coin.

---

### 76. Longest Common Subsequence

**Problem:** Given two strings, find the length of their longest common subsequence (characters don't have to be contiguous but must be in order).

**Example:**
- Input: `text1 = "abcde", text2 = "ace"`
- Output: `3` (LCS is "ace")

**Intuition:** Use a 2D DP table. If characters match, LCS at (i,j) = 1 + LCS at (i-1,j-1). If they don't match, take the max of LCS from the row above or column to the left.

**Dry Run:**
```
     ""  a  c  e
 ""   0  0  0  0
 a    0  1  1  1
 b    0  1  1  1
 c    0  1  2  2
 d    0  1  2  2
 e    0  1  2  3
```

**Solution:**

```javascript
function longestCommonSubsequence(text1, text2) {
  const m = text1.length, n = text2.length;
  const dp = Array.from({ length: m + 1 }, () => Array(n + 1).fill(0));

  for (let i = 1; i <= m; i++) {
    for (let j = 1; j <= n; j++) {
      if (text1[i - 1] === text2[j - 1]) {
        dp[i][j] = dp[i - 1][j - 1] + 1; // characters match
      } else {
        dp[i][j] = Math.max(dp[i - 1][j], dp[i][j - 1]); // take best so far
      }
    }
  }

  return dp[m][n];
}
```

**Complexity:** Time O(m * n), Space O(m * n).

**Edge Cases:** One string empty, identical strings, no common characters.

---

### 77. Longest Increasing Subsequence

**Problem:** Find the length of the longest strictly increasing subsequence.

**Example:**
- Input: `[10, 9, 2, 5, 3, 7, 101, 18]`
- Output: `4` (e.g., [2, 3, 7, 101])

**Intuition:** dp[i] = length of LIS ending at index i. For each element, look at all previous elements: if they are smaller, you can extend their LIS. dp[i] = max(dp[j] + 1) for all j < i where nums[j] < nums[i].

**Dry Run:**
```
[10, 9, 2, 5, 3, 7, 101, 18]
 dp = [1, 1, 1, 1, 1, 1, 1, 1]

 i=3 (5): 2 < 5 -> dp[3] = dp[2]+1 = 2
 i=4 (3): 2 < 3 -> dp[4] = dp[2]+1 = 2
 i=5 (7): 2<7 dp=2, 5<7 dp=3, 3<7 dp=3 -> dp[5] = 3
 i=6 (101): max extends to dp[6] = 4
 i=7 (18): 7<18, dp[5]+1 = 4 -> dp[7] = 4

 max(dp) = 4
```

**Solution:**

```javascript
function lengthOfLIS(nums) {
  const dp = new Array(nums.length).fill(1);

  for (let i = 1; i < nums.length; i++) {
    for (let j = 0; j < i; j++) {
      if (nums[j] < nums[i]) {
        dp[i] = Math.max(dp[i], dp[j] + 1);
      }
    }
  }

  return Math.max(...dp);
}
```

**Complexity:** Time O(n^2), Space O(n). (An O(n log n) approach exists using binary search + patience sorting.)

**Edge Cases:** All same values (returns 1), strictly decreasing, single element.

---

### 78. 0/1 Knapsack

**Problem:** Given n items with weights and values, and a knapsack capacity W, find the maximum value you can carry. Each item can be taken at most once.

**Example:**
- Input: `weights = [1, 3, 4, 5], values = [1, 4, 5, 7], capacity = 7`
- Output: `9` (items with weight 3 and 4, values 4+5=9)

**Intuition:** dp[i][w] = max value using the first i items with capacity w. For each item, you either take it (if it fits) or skip it: dp[i][w] = max(dp[i-1][w], dp[i-1][w-weight[i]] + value[i]).

**Dry Run:**
```
weights = [1, 3, 4, 5], values = [1, 4, 5, 7], W = 7

 For item 0 (w=1, v=1): fill dp row for capacities 1-7
 For item 1 (w=3, v=4): at capacity 3+, can take it
 For item 2 (w=4, v=5): at capacity 7, can take items 1&2 = 4+5 = 9
 Result: 9
```

**Solution:**

```javascript
function knapsack(weights, values, capacity) {
  const n = weights.length;
  const dp = Array.from({ length: n + 1 }, () => Array(capacity + 1).fill(0));

  for (let i = 1; i <= n; i++) {
    for (let w = 0; w <= capacity; w++) {
      dp[i][w] = dp[i - 1][w]; // skip item

      if (weights[i - 1] <= w) {
        // Take item if it gives better value
        dp[i][w] = Math.max(dp[i][w], dp[i - 1][w - weights[i - 1]] + values[i - 1]);
      }
    }
  }

  return dp[n][capacity];
}
```

**Complexity:** Time O(n * W), Space O(n * W). Can optimize to O(W) with 1D array.

**Edge Cases:** Capacity is 0, single item, item heavier than capacity.

---

### 79. Edit Distance

**Problem:** Given two strings, find the minimum number of operations (insert, delete, replace) to convert one string into the other.

**Example:**
- Input: `word1 = "horse", word2 = "ros"`
- Output: `3` (horse -> rorse -> rose -> ros)

**Intuition:** dp[i][j] = minimum edits to convert word1[0..i-1] to word2[0..j-1]. If characters match, no edit needed. Otherwise, try insert (dp[i][j-1]+1), delete (dp[i-1][j]+1), or replace (dp[i-1][j-1]+1).

**Dry Run:**
```
     ""  r  o  s
 ""   0  1  2  3
 h    1  1  2  3
 o    2  2  1  2
 r    3  2  2  2
 s    4  3  3  2
 e    5  4  4  3
```

**Solution:**

```javascript
function minDistance(word1, word2) {
  const m = word1.length, n = word2.length;
  const dp = Array.from({ length: m + 1 }, () => Array(n + 1).fill(0));

  // Base cases: converting empty string
  for (let i = 0; i <= m; i++) dp[i][0] = i;
  for (let j = 0; j <= n; j++) dp[0][j] = j;

  for (let i = 1; i <= m; i++) {
    for (let j = 1; j <= n; j++) {
      if (word1[i - 1] === word2[j - 1]) {
        dp[i][j] = dp[i - 1][j - 1]; // no edit needed
      } else {
        dp[i][j] = 1 + Math.min(
          dp[i - 1][j],     // delete
          dp[i][j - 1],     // insert
          dp[i - 1][j - 1]  // replace
        );
      }
    }
  }

  return dp[m][n];
}
```

**Complexity:** Time O(m * n), Space O(m * n).

**Edge Cases:** One or both strings empty, identical strings (0 edits).

---

### 80. Maximum Product Subarray

**Problem:** Find the contiguous subarray with the largest product.

**Example:**
- Input: `[2, 3, -2, 4]`
- Output: `6` (subarray [2, 3])

**Intuition:** Unlike max sum, a negative number can flip the max to min and vice versa. Track both the current max and current min product. When you hit a negative number, swap them before multiplying.

**Dry Run:**
```
[2, 3, -2, 4]
 maxProd = 2, minProd = 2, result = 2
 num=3: maxProd = max(3, 2*3) = 6, minProd = min(3, 2*3) = 3, result = 6
 num=-2: swap since negative. temp maxProd=6
   maxProd = max(-2, 3*-2) = -2, minProd = min(-2, 6*-2) = -12, result = 6
 num=4: maxProd = max(4, -2*4) = 4, minProd = min(4, -12*4) = -48, result = 6
```

**Solution:**

```javascript
function maxProduct(nums) {
  let maxProd = nums[0];
  let minProd = nums[0];
  let result = nums[0];

  for (let i = 1; i < nums.length; i++) {
    // If negative, swap max and min
    if (nums[i] < 0) {
      [maxProd, minProd] = [minProd, maxProd];
    }

    maxProd = Math.max(nums[i], maxProd * nums[i]);
    minProd = Math.min(nums[i], minProd * nums[i]);

    result = Math.max(result, maxProd);
  }

  return result;
}
```

**Complexity:** Time O(n), Space O(1).

**Edge Cases:** Array with 0, all negatives, single element.

---

## Section 10: Graph Problems (Basics)

Graph questions can seem intimidating, but most of them boil down to BFS or DFS. Know these two traversals well and you can handle the majority of graph problems.

---

### 81. BFS Traversal

**Problem:** Perform Breadth-First Search on a graph represented as an adjacency list.

**Example:**
```
Graph: 0 -- 1, 0 -- 2, 1 -- 3, 2 -- 4
Starting from 0: [0, 1, 2, 3, 4]
```

**Intuition:** BFS explores level by level. Use a queue: start with the source, visit all its neighbors, then all their neighbors, and so on. Use a "visited" set to avoid revisiting nodes.

**Dry Run:**
```
Start: 0, queue=[0], visited={0}
 Dequeue 0: neighbors 1, 2. Enqueue 1, 2. visited={0,1,2}
 Dequeue 1: neighbor 3. Enqueue 3. visited={0,1,2,3}
 Dequeue 2: neighbor 4. Enqueue 4. visited={0,1,2,3,4}
 Dequeue 3: no unvisited neighbors
 Dequeue 4: no unvisited neighbors
 Result: [0, 1, 2, 3, 4]
```

**Solution:**

```javascript
function bfs(graph, start) {
  const visited = new Set();
  const queue = [start];
  const result = [];

  visited.add(start);

  while (queue.length > 0) {
    const node = queue.shift();
    result.push(node);

    for (const neighbor of graph[node]) {
      if (!visited.has(neighbor)) {
        visited.add(neighbor);
        queue.push(neighbor);
      }
    }
  }

  return result;
}

// Usage
const graph = {
  0: [1, 2],
  1: [0, 3],
  2: [0, 4],
  3: [1],
  4: [2]
};
// bfs(graph, 0) -> [0, 1, 2, 3, 4]
```

**Complexity:** Time O(V + E), Space O(V).

**Edge Cases:** Disconnected graph, single node, graph with cycles.

---

### 82. DFS Traversal

**Problem:** Perform Depth-First Search on a graph represented as an adjacency list.

**Example:**
```
Same graph: Starting from 0: [0, 1, 3, 2, 4]
```

**Intuition:** DFS explores as deep as possible before backtracking. Use a stack (or recursion). Visit a node, then immediately visit one of its unvisited neighbors, going deeper each time.

**Solution:**

```javascript
// Iterative DFS
function dfs(graph, start) {
  const visited = new Set();
  const stack = [start];
  const result = [];

  while (stack.length > 0) {
    const node = stack.pop();

    if (visited.has(node)) continue;
    visited.add(node);
    result.push(node);

    // Push neighbors (reverse order for consistent traversal)
    for (let i = graph[node].length - 1; i >= 0; i--) {
      if (!visited.has(graph[node][i])) {
        stack.push(graph[node][i]);
      }
    }
  }

  return result;
}

// Recursive DFS
function dfsRecursive(graph, node, visited = new Set(), result = []) {
  visited.add(node);
  result.push(node);

  for (const neighbor of graph[node]) {
    if (!visited.has(neighbor)) {
      dfsRecursive(graph, neighbor, visited, result);
    }
  }

  return result;
}
```

**Complexity:** Time O(V + E), Space O(V).

**Edge Cases:** Disconnected graph, cycles, single node.

---

### 83. Number of Islands

**Problem:** Given a 2D grid of '1's (land) and '0's (water), count the number of islands (connected groups of '1's).

**Example:**
- Input:
```
[
  ["1","1","0","0","0"],
  ["1","1","0","0","0"],
  ["0","0","1","0","0"],
  ["0","0","0","1","1"]
]
```
- Output: `3`

**Intuition:** Walk through each cell. When you find a '1', that is a new island. Use DFS/BFS to mark all connected '1's as visited (sink them to '0'). Increment the island count.

**Dry Run:**
```
 (0,0) is '1' -> island #1. DFS marks (0,0), (0,1), (1,0), (1,1) as '0'
 (2,2) is '1' -> island #2. DFS marks (2,2) as '0'
 (3,3) is '1' -> island #3. DFS marks (3,3), (3,4) as '0'
 Total: 3
```

**Solution:**

```javascript
function numIslands(grid) {
  if (!grid.length) return 0;

  let count = 0;
  const rows = grid.length, cols = grid[0].length;

  function dfs(r, c) {
    // Out of bounds or water
    if (r < 0 || c < 0 || r >= rows || c >= cols || grid[r][c] === '0') return;

    grid[r][c] = '0'; // mark as visited (sink the land)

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
        dfs(r, c); // sink the entire island
      }
    }
  }

  return count;
}
```

**Complexity:** Time O(rows * cols), Space O(rows * cols) worst case for call stack.

**Edge Cases:** All water (0), all land (1), single cell.

---

### 84. Detect Cycle in Undirected Graph

**Problem:** Determine if an undirected graph contains a cycle.

**Example:**
```
0 -- 1 -- 2
     |
     3

Adding edge 2--0 creates a cycle.
```

**Intuition:** Use DFS. If you visit a node that is already visited and it is not the parent of the current node, you have found a cycle (because in an undirected graph, going back to the parent is expected, but going to any other visited node means a cycle).

**Solution:**

```javascript
function hasCycle(graph, numNodes) {
  const visited = new Set();

  function dfs(node, parent) {
    visited.add(node);

    for (const neighbor of graph[node]) {
      if (!visited.has(neighbor)) {
        if (dfs(neighbor, node)) return true; // cycle found deeper
      } else if (neighbor !== parent) {
        return true; // visited node that's not parent = cycle!
      }
    }

    return false;
  }

  // Check all components (graph might be disconnected)
  for (let i = 0; i < numNodes; i++) {
    if (!visited.has(i)) {
      if (dfs(i, -1)) return true;
    }
  }

  return false;
}
```

**Complexity:** Time O(V + E), Space O(V).

**Edge Cases:** Disconnected graph, self-loop, multiple edges between same nodes.

---

### 85. Shortest Path in Unweighted Graph (BFS)

**Problem:** Find the shortest path from a source to a destination in an unweighted graph.

**Example:**
```
Graph: 0-1, 0-2, 1-3, 2-3, 3-4
Shortest path from 0 to 4: [0, 1, 3, 4] or [0, 2, 3, 4] (length 3)
```

**Intuition:** BFS naturally finds the shortest path in an unweighted graph because it explores all nodes at distance d before any node at distance d+1. Track the parent of each node to reconstruct the path.

**Solution:**

```javascript
function shortestPath(graph, start, end) {
  const visited = new Set();
  const queue = [start];
  const parent = { [start]: null };

  visited.add(start);

  while (queue.length > 0) {
    const node = queue.shift();

    if (node === end) {
      // Reconstruct path
      const path = [];
      let current = end;
      while (current !== null) {
        path.unshift(current);
        current = parent[current];
      }
      return path;
    }

    for (const neighbor of graph[node]) {
      if (!visited.has(neighbor)) {
        visited.add(neighbor);
        parent[neighbor] = node;
        queue.push(neighbor);
      }
    }
  }

  return []; // no path found
}
```

**Complexity:** Time O(V + E), Space O(V).

**Edge Cases:** Start equals end, no path exists, disconnected graph.

---

## Section 11: Miscellaneous / Tricky (Often Asked)

These problems don't fit neatly into one category but are very commonly asked.

---

### 86. Implement a Hash Map from Scratch

**Problem:** Implement a basic hash map with put, get, and remove operations.

**Intuition:** Use an array of "buckets." Hash the key to get a bucket index. Handle collisions using chaining (each bucket is a list of key-value pairs).

**Solution:**

```javascript
class MyHashMap {
  constructor(size = 1000) {
    this.size = size;
    this.buckets = new Array(size).fill(null).map(() => []);
  }

  _hash(key) {
    return key % this.size;
  }

  put(key, value) {
    const index = this._hash(key);
    const bucket = this.buckets[index];

    for (const pair of bucket) {
      if (pair[0] === key) {
        pair[1] = value; // update existing
        return;
      }
    }

    bucket.push([key, value]); // insert new
  }

  get(key) {
    const index = this._hash(key);
    const bucket = this.buckets[index];

    for (const pair of bucket) {
      if (pair[0] === key) return pair[1];
    }

    return -1; // not found
  }

  remove(key) {
    const index = this._hash(key);
    const bucket = this.buckets[index];

    for (let i = 0; i < bucket.length; i++) {
      if (bucket[i][0] === key) {
        bucket.splice(i, 1);
        return;
      }
    }
  }
}
```

**Complexity:** Average O(1) for all operations, O(n/k) worst case where k is bucket count.

**Edge Cases:** Collisions, removing non-existent key, updating existing key.

---

### 87. LRU Cache

**Problem:** Implement a Least Recently Used cache with get and put operations in O(1) time. When the cache is full, evict the least recently used item.

**Intuition:** Use a Map (which maintains insertion order in JavaScript). On get, delete and re-insert to move it to the "most recent" position. On put, if full, delete the first key (oldest).

**Solution:**

```javascript
class LRUCache {
  constructor(capacity) {
    this.capacity = capacity;
    this.cache = new Map(); // Map preserves insertion order in JS
  }

  get(key) {
    if (!this.cache.has(key)) return -1;

    // Move to most recent by deleting and re-inserting
    const val = this.cache.get(key);
    this.cache.delete(key);
    this.cache.set(key, val);
    return val;
  }

  put(key, value) {
    if (this.cache.has(key)) {
      this.cache.delete(key); // remove old position
    }

    this.cache.set(key, value);

    if (this.cache.size > this.capacity) {
      // Delete the least recently used (first item in map)
      const firstKey = this.cache.keys().next().value;
      this.cache.delete(firstKey);
    }
  }
}
```

**Complexity:** Time O(1) for both operations, Space O(capacity).

**Edge Cases:** Get a non-existent key, update existing key, capacity of 1.

---

### 88. Flatten a Nested Array

**Problem:** Given a deeply nested array, return a flat array of all values.

**Example:**
- Input: `[1, [2, [3, [4]], 5]]`
- Output: `[1, 2, 3, 4, 5]`

**Intuition:** Use recursion. For each element, if it is an array, recursively flatten it. If it is a value, add it to the result.

**Solution:**

```javascript
// Recursive
function flatten(arr) {
  const result = [];

  for (const item of arr) {
    if (Array.isArray(item)) {
      result.push(...flatten(item)); // recursively flatten
    } else {
      result.push(item);
    }
  }

  return result;
}

// Using built-in (know this exists, but explain the recursive version)
function flattenBuiltIn(arr) {
  return arr.flat(Infinity);
}
```

**Complexity:** Time O(n) where n is total elements, Space O(d) where d is max depth.

**Edge Cases:** Already flat, empty array, very deeply nested.

---

### 89. Find All Pairs with Given Sum

**Problem:** Given an array and a target sum, find all pairs that add up to the target.

**Example:**
- Input: `arr = [1, 5, 7, -1, 5], target = 6`
- Output: `[[1, 5], [1, 5], [7, -1]]`

**Intuition:** Use a hash map (frequency map). For each element, check if the complement (target - element) has been seen. If so, form a pair.

**Solution:**

```javascript
function findPairs(arr, target) {
  const result = [];
  const freq = {};

  for (const num of arr) {
    const complement = target - num;

    if (freq[complement] > 0) {
      result.push([complement, num]);
      freq[complement]--; // use up one occurrence
    } else {
      freq[num] = (freq[num] || 0) + 1;
    }
  }

  return result;
}
```

**Complexity:** Time O(n), Space O(n).

**Edge Cases:** No valid pairs, duplicate pairs, negative numbers.

---

### 90. Roman to Integer

**Problem:** Convert a Roman numeral string to an integer.

**Example:**
- Input: `"MCMXCIV"`
- Output: `1994` (M=1000, CM=900, XC=90, IV=4)

**Intuition:** Walk through the string. If the current symbol is smaller than the next one, subtract it (like IV = 5-1 = 4). Otherwise, add it.

**Dry Run:**
```
"MCMXCIV"
 M(1000): next is C(100) < M -> add 1000. total=1000
 C(100): next is M(1000) > C -> subtract 100. total=900
 M(1000): next is X(10) < M -> add 1000. total=1900
 X(10): next is C(100) > X -> subtract 10. total=1890
 C(100): next is I(1) < C -> add 100. total=1990
 I(1): next is V(5) > I -> subtract 1. total=1989
 V(5): last -> add 5. total=1994
```

**Solution:**

```javascript
function romanToInt(s) {
  const map = { I: 1, V: 5, X: 10, L: 50, C: 100, D: 500, M: 1000 };
  let total = 0;

  for (let i = 0; i < s.length; i++) {
    // If current value is less than next, subtract it
    if (i + 1 < s.length && map[s[i]] < map[s[i + 1]]) {
      total -= map[s[i]];
    } else {
      total += map[s[i]];
    }
  }

  return total;
}
```

**Complexity:** Time O(n), Space O(1).

**Edge Cases:** Single character, subtraction cases (IV, IX, XL, XC, CD, CM).

---

### 91. Integer to Roman

**Problem:** Convert an integer to a Roman numeral string.

**Example:**
- Input: `1994`
- Output: `"MCMXCIV"`

**Intuition:** Use a greedy approach. Start with the largest value and subtract as many times as possible, appending the corresponding symbol each time.

**Solution:**

```javascript
function intToRoman(num) {
  const values =  [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1];
  const symbols = ["M","CM","D","CD","C","XC","L","XL","X","IX","V","IV","I"];

  let result = "";

  for (let i = 0; i < values.length; i++) {
    while (num >= values[i]) {
      result += symbols[i];
      num -= values[i];
    }
  }

  return result;
}
```

**Complexity:** Time O(1) (bounded by 3999), Space O(1).

**Edge Cases:** Small numbers (1-3), numbers with many subtraction rules.

---

### 92. Excel Column Number to Title

**Problem:** Convert a column number to its Excel column title (1 -> A, 26 -> Z, 27 -> AA, etc.).

**Example:**
- Input: `28`
- Output: `"AB"`

**Intuition:** It is like converting to base 26, but 1-indexed (A=1, not A=0). So subtract 1 before taking modulo.

**Dry Run:**
```
n = 28
 n-1 = 27, 27 % 26 = 1 -> 'B', n = floor(27/26) = 1
 n-1 = 0, 0 % 26 = 0 -> 'A', n = floor(0/26) = 0
 Result (reversed): "AB"
```

**Solution:**

```javascript
function convertToTitle(columnNumber) {
  let result = "";

  while (columnNumber > 0) {
    columnNumber--; // make it 0-indexed
    result = String.fromCharCode(65 + (columnNumber % 26)) + result;
    columnNumber = Math.floor(columnNumber / 26);
  }

  return result;
}
```

**Complexity:** Time O(log26(n)), Space O(1).

**Edge Cases:** n = 1 (A), n = 26 (Z), n = 27 (AA), n = 702 (ZZ).

---

### 93. Power Set

**Problem:** Generate all subsets of a set (same as problem 59, but using bit manipulation).

**Example:**
- Input: `[1, 2, 3]`
- Output: `[[], [1], [2], [1,2], [3], [1,3], [2,3], [1,2,3]]`

**Intuition:** For n elements, there are 2^n subsets. Use numbers 0 to 2^n - 1 as bit masks. If bit j is set in number i, include element j in subset i.

**Solution:**

```javascript
function powerSet(nums) {
  const result = [];
  const total = 1 << nums.length; // 2^n

  for (let i = 0; i < total; i++) {
    const subset = [];

    for (let j = 0; j < nums.length; j++) {
      if (i & (1 << j)) {  // if bit j is set
        subset.push(nums[j]);
      }
    }

    result.push(subset);
  }

  return result;
}
```

**Complexity:** Time O(n * 2^n), Space O(n * 2^n) for output.

**Edge Cases:** Empty set, single element.

---

### 94. Majority Element (Boyer-Moore Voting)

**Problem:** Find the element that appears more than n/2 times.

**Example:**
- Input: `[2, 2, 1, 1, 1, 2, 2]`
- Output: `2`

**Intuition:** Boyer-Moore Voting: maintain a candidate and a count. Walk through the array. If count is 0, pick the current element as the new candidate. If the current element matches the candidate, increment count. Otherwise, decrement. The majority element will survive because it has more than n/2 occurrences.

**Dry Run:**
```
[2, 2, 1, 1, 1, 2, 2]
 candidate=2, count=1
 2 == 2: count=2
 1 != 2: count=1
 1 != 2: count=0
 1: count=0, new candidate=1, count=1
 2 != 1: count=0
 2: count=0, new candidate=2, count=1
 Result: 2
```

**Solution:**

```javascript
function majorityElement(nums) {
  let candidate = null;
  let count = 0;

  for (const num of nums) {
    if (count === 0) {
      candidate = num;
    }
    count += (num === candidate) ? 1 : -1;
  }

  return candidate;
}
```

**Complexity:** Time O(n), Space O(1).

**Edge Cases:** All same elements, majority element at start or end.

---

### 95. Spiral Matrix Traversal

**Problem:** Given an m x n matrix, return all elements in spiral order.

**Example:**
- Input:
```
[
  [1,  2,  3],
  [4,  5,  6],
  [7,  8,  9]
]
```
- Output: `[1, 2, 3, 6, 9, 8, 7, 4, 5]`

**Intuition:** Use four boundaries: top, bottom, left, right. Traverse right along the top row, then down the right column, then left along the bottom row, then up the left column. After each traversal, shrink the corresponding boundary.

**Dry Run:**
```
 top=0, bottom=2, left=0, right=2
 Right: 1, 2, 3 -> top=1
 Down: 6, 9 -> right=1
 Left: 8, 7 -> bottom=1
 Up: 4 -> left=1
 Right: 5 -> top=2
 top > bottom, stop.
 Result: [1, 2, 3, 6, 9, 8, 7, 4, 5]
```

**Solution:**

```javascript
function spiralOrder(matrix) {
  if (!matrix.length) return [];

  const result = [];
  let top = 0, bottom = matrix.length - 1;
  let left = 0, right = matrix[0].length - 1;

  while (top <= bottom && left <= right) {
    // Traverse right
    for (let i = left; i <= right; i++) result.push(matrix[top][i]);
    top++;

    // Traverse down
    for (let i = top; i <= bottom; i++) result.push(matrix[i][right]);
    right--;

    // Traverse left
    if (top <= bottom) {
      for (let i = right; i >= left; i--) result.push(matrix[bottom][i]);
      bottom--;
    }

    // Traverse up
    if (left <= right) {
      for (let i = bottom; i >= top; i--) result.push(matrix[i][left]);
      left++;
    }
  }

  return result;
}
```

**Complexity:** Time O(m * n), Space O(1) excluding output.

**Edge Cases:** Single row, single column, 1x1 matrix, rectangular matrix.

---

## Bonus: Pattern Recognition Guide

When you see a problem in an interview, look for these clues to pick the right approach:

| If you see... | Think about... |
|---|---|
| "Find pair/triplet with a given sum" | **Two Pointers** (sorted array) or **Hash Map** |
| "Subarray with some condition (max sum, length, etc.)" | **Sliding Window** or **Kadane's Algorithm** |
| "Sorted array + search for something" | **Binary Search** |
| "Generate all combinations / permutations / subsets" | **Backtracking** (recursion with undo) |
| "Minimum/maximum of something with choices" | **Dynamic Programming** or **Greedy** |
| "Shortest path (unweighted)" | **BFS** |
| "Shortest path (weighted)" | **Dijkstra's** or **Bellman-Ford** |
| "Connected components / reachability" | **DFS** or **Union-Find** |
| "Top K elements / Kth largest" | **Heap (Priority Queue)** or QuickSelect |
| "Valid brackets / matching / nesting" | **Stack** |
| "Tree traversal level by level" | **BFS (Queue)** |
| "Tree path / height / depth" | **DFS (Recursion)** |
| "String pattern matching" | **Sliding Window** or **Two Pointers** |
| "Frequency of characters/elements" | **Hash Map (Frequency Map)** |
| "In-place array manipulation" | **Two Pointers** |
| "Linked list cycle or middle" | **Fast and Slow Pointers (Floyd's)** |
| "Overlapping subproblems" | **Dynamic Programming (Memoization or Tabulation)** |
| "Sort with specific constraint (0s,1s,2s)" | **Dutch National Flag (Three Pointers)** |
| "Next greater / smaller element" | **Monotonic Stack** |
| "Merge intervals / overlapping ranges" | **Sort + Linear Scan** |
| "Matrix search (sorted rows and columns)" | **Start from top-right corner** |
| "Palindrome check" | **Two Pointers (expand from center or compare ends)** |
| "Count/detect cycle in graph" | **DFS with visited states** or **Union-Find** |
| "Topological ordering / dependency resolution" | **Topological Sort (BFS with indegree / DFS)** |
| "Minimum spanning tree" | **Kruskal's** or **Prim's** |

---

## Difficulty Progression Strategy

The way you practice matters as much as what you practice. Here is a progression plan:

### Phase 1: Build Foundation (Week 1-2)
- Solve **Section 1 (Warm-Up)** problems until you can do them in under 5 minutes each
- These build your fluency with loops, conditions, and basic data structures
- Do not skip these even if they seem too easy. Speed matters.

### Phase 2: Core Patterns (Week 3-5)
- Work through **Sections 2-4** (Arrays, Strings, Searching & Sorting)
- Focus on understanding the pattern, not memorizing solutions
- After solving each problem, ask yourself: "What pattern did I use? Where else could I apply it?"
- Aim for 3-5 problems per day

### Phase 3: Data Structure Mastery (Week 5-7)
- Cover **Sections 5-6** (Linked Lists, Stacks & Queues)
- Draw the data structure on paper before coding
- Practice pointer manipulation (linked lists) until it becomes second nature

### Phase 4: Recursion and Trees (Week 7-9)
- Work through **Sections 7-8** (Recursion, Backtracking, Trees)
- Start every recursion problem by identifying: base case, recursive case, what changes between calls
- For trees: think recursively. Most tree problems have elegant recursive solutions.

### Phase 5: Advanced Topics (Week 9-12)
- Tackle **Sections 9-10** (DP, Graphs)
- For DP: always start with the brute force recursive solution, then add memoization, then convert to bottom-up if needed
- For Graphs: make sure BFS and DFS are second nature before attempting harder problems

### Phase 6: Mixed Practice (Ongoing)
- Work through **Section 11** (Miscellaneous)
- Do timed practice: pick a random problem and solve it in 20-30 minutes
- Practice explaining your approach out loud (this is crucial for interviews)

### General Tips
1. **Don't look at the solution for at least 20 minutes.** Struggling is where learning happens.
2. **If you're stuck, think about which pattern applies** using the Pattern Recognition Guide above.
3. **After solving, always look at other approaches.** There is often a more elegant way.
4. **Revisit solved problems after a week.** If you can not solve it again quickly, you did not really learn it.
5. **Practice on paper or a whiteboard** at least some of the time. Many interviews still use them.
6. **Explain your approach before coding.** In real interviews, communication is scored alongside correctness.
7. **Test your code mentally with edge cases** before declaring you are done.

---

**You now have 95 interview-ready problems with clear explanations, clean code, and the patterns to recognize what approach to use. Practice consistently and these patterns will become instinct. Good luck!**
