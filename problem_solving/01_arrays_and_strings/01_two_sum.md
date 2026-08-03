# Lesson 1: Two Sum

## Problem Statement

Given an array of integers `nums` and an integer `target`, return the **indices** of the two numbers that add up to the target.

- Each input has **exactly one solution**
- You may not use the same element twice

### Examples

```
Input:  nums = [2, 7, 11, 15], target = 9
Output: [0, 1]
Explanation: nums[0] + nums[1] = 2 + 7 = 9

Input:  nums = [3, 2, 4], target = 6
Output: [1, 2]
Explanation: nums[1] + nums[2] = 2 + 4 = 6
```

---

## Step-by-Step Approach

### Approach 1: Brute Force (Simple but Slow)

1. Use two nested loops
2. For each number, check every other number to see if they add up to the target
3. If found, return both indices

**Problem**: This checks every possible pair, making it O(n^2) — too slow for large arrays.

### Approach 2: Hash Map (Optimal)

The key insight: if we need `nums[i] + nums[j] = target`, then for each number we see, we need to find `target - nums[i]` somewhere in the array.

1. Create an empty hash map (object/dictionary)
2. Loop through the array one element at a time
3. For the current number, calculate `complement = target - current_number`
4. Check if the complement already exists in our hash map
   - If YES: we found our pair! Return [index of complement, current index]
   - If NO: store the current number and its index in the hash map
5. Continue until we find the answer

**Why this works**: As we walk through the array, we "remember" every number we've seen. When we find a number whose complement we've already seen, we have our answer.

---

## Solution in JavaScript

```javascript
// Approach 1: Brute Force - O(n^2) time, O(1) space
function twoSumBrute(nums, target) {
    for (let i = 0; i < nums.length; i++) {
        for (let j = i + 1; j < nums.length; j++) {
            if (nums[i] + nums[j] === target) {
                return [i, j];
            }
        }
    }
    return []; // no solution found
}

// Approach 2: Hash Map - O(n) time, O(n) space
function twoSum(nums, target) {
    const map = {}; // stores { number: index }

    for (let i = 0; i < nums.length; i++) {
        const complement = target - nums[i];

        // Check if we've seen the complement before
        if (complement in map) {
            return [map[complement], i];
        }

        // Remember this number and its index
        map[nums[i]] = i;
    }

    return []; // no solution found
}

// Test
console.log(twoSum([2, 7, 11, 15], 9)); // [0, 1]
console.log(twoSum([3, 2, 4], 6));       // [1, 2]
console.log(twoSum([3, 3], 6));           // [0, 1]
```

## Solution in Python

```python
# Approach 1: Brute Force - O(n^2) time, O(1) space
def two_sum_brute(nums, target):
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                return [i, j]
    return []

# Approach 2: Hash Map - O(n) time, O(n) space
def two_sum(nums, target):
    seen = {}  # stores { number: index }

    for i, num in enumerate(nums):
        complement = target - num

        # Check if we've seen the complement before
        if complement in seen:
            return [seen[complement], i]

        # Remember this number and its index
        seen[num] = i

    return []

# Test
print(two_sum([2, 7, 11, 15], 9))  # [0, 1]
print(two_sum([3, 2, 4], 6))       # [1, 2]
print(two_sum([3, 3], 6))           # [0, 1]
```

---

## Walkthrough Example

Let's trace through `nums = [2, 7, 11, 15]`, `target = 9`:

```
Step 1: i=0, num=2, complement=9-2=7
        map = {}          → 7 not in map
        map = {2: 0}      → store 2 at index 0

Step 2: i=1, num=7, complement=9-7=2
        map = {2: 0}      → 2 IS in map at index 0!
        Return [0, 1]     ✓
```

---

## Complexity Analysis

| Approach   | Time     | Space   |
|-----------|----------|---------|
| Brute Force | O(n^2) | O(1)   |
| Hash Map    | O(n)   | O(n)   |

- **Time O(n)**: We loop through the array once. Hash map lookup is O(1).
- **Space O(n)**: In the worst case, we store all n elements in the hash map.

---

## Key Takeaways

1. **Hash maps trade space for time** — a very common pattern in interviews
2. When you need to find a pair that satisfies a condition, think "complement" — what do I need, and have I seen it before?
3. Always consider whether you need indices or values — this changes the approach
4. This pattern (single-pass hash map) appears in many problems
