# Lesson 26: Binary Search

## Problem Statement

Given a **sorted** array of integers `nums` and a target value `target`, return the index of `target` if it exists in the array. If not, return `-1`.

### Examples

```
Input: nums = [-1, 0, 3, 5, 9, 12], target = 9
Output: 4
Explanation: 9 exists in nums at index 4.

Input: nums = [-1, 0, 3, 5, 9, 12], target = 2
Output: -1
Explanation: 2 does not exist in nums.

Input: nums = [5], target = 5
Output: 0
```

---

## Step-by-Step Approach

### Approach 1: Linear Search (Brute Force)

1. Iterate through every element in the array.
2. If the current element equals the target, return the index.
3. If we finish the loop without finding it, return -1.

This ignores the fact that the array is sorted and runs in O(n).

### Approach 2: Binary Search (Iterative)

The key insight: since the array is sorted, we can eliminate **half** of the remaining elements with each comparison.

1. Set two pointers: `left = 0` and `right = nums.length - 1`.
2. While `left <= right`:
   - Compute `mid = left + Math.floor((right - left) / 2)` (avoids integer overflow).
   - If `nums[mid] === target`, return `mid`.
   - If `nums[mid] < target`, the target must be in the right half: set `left = mid + 1`.
   - If `nums[mid] > target`, the target must be in the left half: set `right = mid - 1`.
3. If the loop ends, the target is not in the array. Return -1.

### Approach 3: Binary Search (Recursive)

Same logic, but expressed recursively:

1. Base case: if `left > right`, return -1.
2. Compute `mid`.
3. If found, return `mid`. Otherwise recurse on the appropriate half.

### When to Use `left <= right` vs `left < right`

| Condition | Search Space | Use When |
|---|---|---|
| `left <= right` | Inclusive on both ends `[left, right]` | You need to check the element where `left == right`. Standard for "find exact target." |
| `left < right` | The loop exits when `left == right`, meaning one candidate remains | You are narrowing down to a single position (e.g., "find the minimum in rotated array", "find insertion point"). |

Rule of thumb: if you use `right = mid - 1`, pair it with `left <= right`. If you use `right = mid` (without -1), pair it with `left < right` to avoid infinite loops.

---

## Solution in JavaScript

### Iterative

```javascript
function binarySearch(nums, target) {
    let left = 0;
    let right = nums.length - 1;

    while (left <= right) {
        const mid = left + Math.floor((right - left) / 2);

        if (nums[mid] === target) {
            return mid;
        } else if (nums[mid] < target) {
            left = mid + 1;
        } else {
            right = mid - 1;
        }
    }

    return -1;
}
```

### Recursive

```javascript
function binarySearchRecursive(nums, target, left = 0, right = nums.length - 1) {
    if (left > right) return -1;

    const mid = left + Math.floor((right - left) / 2);

    if (nums[mid] === target) return mid;
    if (nums[mid] < target) return binarySearchRecursive(nums, target, mid + 1, right);
    return binarySearchRecursive(nums, target, left, mid - 1);
}
```

---

## Solution in Python

### Iterative

```python
def binary_search(nums: list[int], target: int) -> int:
    left, right = 0, len(nums) - 1

    while left <= right:
        mid = left + (right - left) // 2

        if nums[mid] == target:
            return mid
        elif nums[mid] < target:
            left = mid + 1
        else:
            right = mid - 1

    return -1
```

### Recursive

```python
def binary_search_recursive(nums: list[int], target: int,
                            left: int = 0, right: int = None) -> int:
    if right is None:
        right = len(nums) - 1

    if left > right:
        return -1

    mid = left + (right - left) // 2

    if nums[mid] == target:
        return mid
    elif nums[mid] < target:
        return binary_search_recursive(nums, target, mid + 1, right)
    else:
        return binary_search_recursive(nums, target, left, mid - 1)
```

---

## Walkthrough Example

**Input:** `nums = [-1, 0, 3, 5, 9, 12]`, `target = 9`

```
Step 1: left=0, right=5
        mid = 0 + (5-0)//2 = 2
        nums[2] = 3 < 9  -->  left = 3

Step 2: left=3, right=5
        mid = 3 + (5-3)//2 = 4
        nums[4] = 9 == 9  -->  return 4
```

**Result:** `4` (found in 2 steps instead of scanning all 6 elements)

**Input:** `nums = [-1, 0, 3, 5, 9, 12]`, `target = 2`

```
Step 1: left=0, right=5
        mid=2, nums[2]=3 > 2  -->  right = 1

Step 2: left=0, right=1
        mid=0, nums[0]=-1 < 2  -->  left = 1

Step 3: left=1, right=1
        mid=1, nums[1]=0 < 2  -->  left = 2

Step 4: left=2, right=1  -->  left > right, exit loop

Return -1 (not found)
```

---

## Complexity Analysis

| Approach | Time Complexity | Space Complexity | Notes |
|---|---|---|---|
| Linear Search | O(n) | O(1) | Ignores sorted property |
| Binary Search (Iterative) | O(log n) | O(1) | Optimal for sorted arrays |
| Binary Search (Recursive) | O(log n) | O(log n) | Call stack uses extra space |

Why O(log n)? Each step cuts the search space in half. For n elements, after k steps we have n / 2^k elements left. When n / 2^k = 1, we get k = log2(n).

---

## Key Takeaways

1. **Binary search requires a sorted array.** Always confirm the array is sorted before applying it.
2. **Use `mid = left + (right - left) / 2`** instead of `(left + right) / 2` to prevent integer overflow in languages with fixed-size integers.
3. **Iterative is preferred in interviews** because it avoids stack overflow on large inputs and uses O(1) space.
4. **The `left <= right` vs `left < right` choice** depends on your boundary update logic. Mismatching them is the most common source of infinite loops or off-by-one errors.
5. **Binary search is the foundation** for many advanced problems: rotated arrays, finding boundaries, searching in 2D matrices, and more.
6. **When in doubt, trace through a small example** (2-3 elements) to verify your loop terminates correctly and handles edge cases like single-element arrays.
