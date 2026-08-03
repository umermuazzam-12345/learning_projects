# Lesson 3: Find Duplicates in an Array

## Problem Statement

Given an array of integers, find all elements that appear **more than once**.

### Examples

```
Input:  [1, 3, 4, 2, 2]
Output: [2]

Input:  [4, 3, 2, 7, 8, 2, 3, 1]
Output: [2, 3]

Input:  [1, 2, 3, 4]
Output: []  (no duplicates)
```

---

## Step-by-Step Approach

### Approach 1: Brute Force (Nested Loops)

1. For each element, compare it with every other element
2. If a match is found, add it to the result (if not already added)

### Approach 2: Sorting

1. Sort the array
2. Walk through it — duplicates will be next to each other
3. If `arr[i] === arr[i-1]`, it's a duplicate

### Approach 3: Hash Set (Optimal)

1. Create a `seen` set to track numbers we've encountered
2. Create a `duplicates` set to track numbers we've seen more than once
3. Loop through the array:
   - If the number is already in `seen`, add it to `duplicates`
   - Otherwise, add it to `seen`
4. Return the duplicates

**Why a Set?** Sets automatically handle uniqueness — if we add 2 twice to duplicates, it's still stored only once.

---

## Solution in JavaScript

```javascript
// Approach 1: Brute Force - O(n^2) time, O(n) space
function findDuplicatesBrute(nums) {
    const duplicates = [];

    for (let i = 0; i < nums.length; i++) {
        for (let j = i + 1; j < nums.length; j++) {
            if (nums[i] === nums[j] && !duplicates.includes(nums[i])) {
                duplicates.push(nums[i]);
            }
        }
    }

    return duplicates;
}

// Approach 2: Sorting - O(n log n) time, O(1) extra space
function findDuplicatesSort(nums) {
    nums.sort((a, b) => a - b);
    const duplicates = [];

    for (let i = 1; i < nums.length; i++) {
        if (nums[i] === nums[i - 1] && !duplicates.includes(nums[i])) {
            duplicates.push(nums[i]);
        }
    }

    return duplicates;
}

// Approach 3: Hash Set - O(n) time, O(n) space
function findDuplicates(nums) {
    const seen = new Set();
    const duplicates = new Set();

    for (const num of nums) {
        if (seen.has(num)) {
            duplicates.add(num); // seen before → it's a duplicate
        } else {
            seen.add(num);       // first time seeing this number
        }
    }

    return [...duplicates]; // convert Set to Array
}

// Test
console.log(findDuplicates([1, 3, 4, 2, 2]));           // [2]
console.log(findDuplicates([4, 3, 2, 7, 8, 2, 3, 1]));  // [2, 3]
console.log(findDuplicates([1, 2, 3, 4]));                // []
```

## Solution in Python

```python
# Approach 1: Brute Force - O(n^2) time, O(n) space
def find_duplicates_brute(nums):
    duplicates = []
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] == nums[j] and nums[i] not in duplicates:
                duplicates.append(nums[i])
    return duplicates

# Approach 2: Sorting - O(n log n) time, O(1) extra space
def find_duplicates_sort(nums):
    nums.sort()
    duplicates = []
    for i in range(1, len(nums)):
        if nums[i] == nums[i - 1] and nums[i] not in duplicates:
            duplicates.append(nums[i])
    return duplicates

# Approach 3: Hash Set - O(n) time, O(n) space
def find_duplicates(nums):
    seen = set()
    duplicates = set()

    for num in nums:
        if num in seen:
            duplicates.add(num)  # seen before → it's a duplicate
        else:
            seen.add(num)        # first time seeing this number

    return list(duplicates)

# Test
print(find_duplicates([1, 3, 4, 2, 2]))           # [2]
print(find_duplicates([4, 3, 2, 7, 8, 2, 3, 1]))  # [2, 3]
print(find_duplicates([1, 2, 3, 4]))                # []
```

---

## Walkthrough Example

Hash Set approach on `[4, 3, 2, 7, 8, 2, 3, 1]`:

```
num=4: seen={},          4 not in seen → seen={4}
num=3: seen={4},         3 not in seen → seen={4,3}
num=2: seen={4,3},       2 not in seen → seen={4,3,2}
num=7: seen={4,3,2},     7 not in seen → seen={4,3,2,7}
num=8: seen={4,3,2,7},   8 not in seen → seen={4,3,2,7,8}
num=2: seen={4,3,2,7,8}, 2 IS in seen → duplicates={2}
num=3: seen={4,3,2,7,8}, 3 IS in seen → duplicates={2,3}
num=1: seen={4,3,2,7,8}, 1 not in seen → seen={4,3,2,7,8,1}

Result: [2, 3] ✓
```

---

## Complexity Analysis

| Approach    | Time       | Space |
|------------|------------|-------|
| Brute Force | O(n^2)    | O(n)  |
| Sorting     | O(n log n) | O(1)  |
| Hash Set    | O(n)       | O(n)  |

---

## Key Takeaways

1. **Sets** are perfect for tracking "have I seen this before?" questions
2. Using **two sets** (seen + duplicates) is a clean pattern for finding duplicates
3. The trade-off: sorting uses less space but more time; hash sets use more space but less time
4. In JavaScript, always use `new Set()` — not plain objects — for set operations
5. This pattern generalizes: find elements appearing k times, find unique elements, etc.
