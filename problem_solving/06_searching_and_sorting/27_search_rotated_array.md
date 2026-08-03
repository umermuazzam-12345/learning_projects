# Lesson 27: Search in Rotated Sorted Array

## Problem Statement

You are given an integer array `nums` sorted in ascending order, which has been **rotated** at some unknown pivot index. For example, `[0,1,2,4,5,6,7]` might become `[4,5,6,7,0,1,2]`.

Given the rotated array `nums` and an integer `target`, return the index of `target` if it is in the array, or `-1` if it is not.

You must write an algorithm with **O(log n)** runtime complexity.

All values in `nums` are **unique**.

### Examples

```
Input: nums = [4, 5, 6, 7, 0, 1, 2], target = 0
Output: 4

Input: nums = [4, 5, 6, 7, 0, 1, 2], target = 3
Output: -1

Input: nums = [1], target = 0
Output: -1

Input: nums = [6, 7, 1, 2, 3, 4, 5], target = 7
Output: 1
```

---

## Step-by-Step Approach

### Approach 1: Brute Force (Linear Scan)

Scan every element. O(n) time. Does not meet the O(log n) requirement but serves as a baseline.

### Approach 2: Find Pivot + Two Binary Searches

1. Use binary search to find the rotation pivot (the smallest element).
2. Determine which sorted half the target lies in.
3. Run a standard binary search on that half.

This works but requires two passes.

### Approach 3: Modified Binary Search (Single Pass) -- Optimal

The key insight: **at any midpoint, at least one half of the array is guaranteed to be sorted.** We can check which half is sorted and decide whether the target falls within that sorted half.

1. Set `left = 0`, `right = nums.length - 1`.
2. While `left <= right`:
   - Compute `mid`.
   - If `nums[mid] === target`, return `mid`.
   - **Determine which half is sorted:**
     - If `nums[left] <= nums[mid]`, the **left half** `[left..mid]` is sorted:
       - If `nums[left] <= target < nums[mid]`, search left: `right = mid - 1`.
       - Otherwise, search right: `left = mid + 1`.
     - Else, the **right half** `[mid..right]` is sorted:
       - If `nums[mid] < target <= nums[right]`, search right: `left = mid + 1`.
       - Otherwise, search left: `right = mid - 1`.
3. Return -1 if not found.

**Why does this work?** A rotation splits the sorted array into two sorted subarrays. When we pick a midpoint, it falls in one of these subarrays. The subarray it falls in (from its boundary to mid) is fully sorted, so we can definitively check if the target is within that range.

---

## Solution in JavaScript

```javascript
function search(nums, target) {
    let left = 0;
    let right = nums.length - 1;

    while (left <= right) {
        const mid = left + Math.floor((right - left) / 2);

        if (nums[mid] === target) {
            return mid;
        }

        // Left half is sorted
        if (nums[left] <= nums[mid]) {
            if (nums[left] <= target && target < nums[mid]) {
                right = mid - 1;   // target is in sorted left half
            } else {
                left = mid + 1;    // target is in right half
            }
        }
        // Right half is sorted
        else {
            if (nums[mid] < target && target <= nums[right]) {
                left = mid + 1;    // target is in sorted right half
            } else {
                right = mid - 1;   // target is in left half
            }
        }
    }

    return -1;
}
```

---

## Solution in Python

```python
def search(nums: list[int], target: int) -> int:
    left, right = 0, len(nums) - 1

    while left <= right:
        mid = left + (right - left) // 2

        if nums[mid] == target:
            return mid

        # Left half is sorted
        if nums[left] <= nums[mid]:
            if nums[left] <= target < nums[mid]:
                right = mid - 1
            else:
                left = mid + 1
        # Right half is sorted
        else:
            if nums[mid] < target <= nums[right]:
                left = mid + 1
            else:
                right = mid - 1

    return -1
```

---

## Walkthrough Example

**Input:** `nums = [4, 5, 6, 7, 0, 1, 2]`, `target = 0`

```
Array indices:  0  1  2  3  4  5  6
Array values:  [4, 5, 6, 7, 0, 1, 2]

Step 1: left=0, right=6
        mid = 3, nums[3] = 7
        7 != 0
        Is left half sorted? nums[0]=4 <= nums[3]=7  --> YES
        Is target in [4, 7)? 0 is NOT in [4, 7)
        --> left = 4

Step 2: left=4, right=6
        mid = 5, nums[5] = 1
        1 != 0
        Is left half sorted? nums[4]=0 <= nums[5]=1  --> YES
        Is target in [0, 1)? 0 IS in [0, 1)
        --> right = 4

Step 3: left=4, right=4
        mid = 4, nums[4] = 0
        0 == 0  --> return 4
```

**Result:** `4`

**Visual of the rotation:**
```
Original sorted: [0, 1, 2, 4, 5, 6, 7]
                              ^-- pivot
Rotated:         [4, 5, 6, 7, 0, 1, 2]
                  sorted half | sorted half
```

---

## Complexity Analysis

| Approach | Time Complexity | Space Complexity | Notes |
|---|---|---|---|
| Linear Scan | O(n) | O(1) | Does not use sorted property |
| Find Pivot + Two Binary Searches | O(log n) | O(1) | Two passes, slightly more code |
| Modified Binary Search (Single Pass) | O(log n) | O(1) | Optimal, one clean pass |

---

## Key Takeaways

1. **At least one half is always sorted.** This is the critical observation. At any midpoint in a rotated sorted array, one of the two halves must be in order.
2. **Check the sorted half first.** If the target falls within the sorted half's range, go there. Otherwise, go to the other half.
3. **The condition `nums[left] <= nums[mid]`** uses `<=` (not `<`) to handle the case where `left == mid` (e.g., two-element subarray).
4. **This is a top interview question** (LeetCode 33). It tests your ability to adapt binary search to non-standard conditions.
5. **Common mistakes:**
   - Using `<` instead of `<=` when checking if the left half is sorted.
   - Forgetting to handle the boundaries correctly in the range checks (`<=` on one side, `<` on the other).
6. **Follow-up:** What if duplicates are allowed? Then `nums[left] == nums[mid]` does not tell you which half is sorted. You must handle this by incrementing `left` (worst case degrades to O(n)).
