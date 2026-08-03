# Lesson 5: Merge Two Sorted Arrays

## Problem Statement

Given two sorted arrays `nums1` and `nums2`, merge them into a single sorted array.

### Examples

```
Input:  nums1 = [1, 3, 5], nums2 = [2, 4, 6]
Output: [1, 2, 3, 4, 5, 6]

Input:  nums1 = [1, 2, 3], nums2 = [4, 5, 6]
Output: [1, 2, 3, 4, 5, 6]

Input:  nums1 = [], nums2 = [1, 2]
Output: [1, 2]
```

---

## Step-by-Step Approach

### Approach 1: Concatenate and Sort

1. Combine both arrays into one
2. Sort the result

This works but doesn't take advantage of the arrays already being sorted.

### Approach 2: Two Pointer Merge (Optimal)

Since both arrays are already sorted, we can merge them in one pass:

1. Create a pointer `i` for nums1 and `j` for nums2, both starting at 0
2. Create an empty result array
3. Compare `nums1[i]` and `nums2[j]`:
   - If `nums1[i]` is smaller (or equal), push it to result and move `i` forward
   - Otherwise, push `nums2[j]` to result and move `j` forward
4. When one array is exhausted, append the remaining elements from the other array

**Why this works**: Both arrays are sorted, so the smallest unprocessed element is always at one of the two pointers.

---

## Solution in JavaScript

```javascript
// Approach 1: Concatenate and Sort - O((n+m) log(n+m)) time
function mergeSortedSimple(nums1, nums2) {
    return [...nums1, ...nums2].sort((a, b) => a - b);
}

// Approach 2: Two Pointer - O(n + m) time, O(n + m) space
function mergeSorted(nums1, nums2) {
    const result = [];
    let i = 0; // pointer for nums1
    let j = 0; // pointer for nums2

    // Compare elements from both arrays
    while (i < nums1.length && j < nums2.length) {
        if (nums1[i] <= nums2[j]) {
            result.push(nums1[i]);
            i++;
        } else {
            result.push(nums2[j]);
            j++;
        }
    }

    // Add remaining elements from nums1 (if any)
    while (i < nums1.length) {
        result.push(nums1[i]);
        i++;
    }

    // Add remaining elements from nums2 (if any)
    while (j < nums2.length) {
        result.push(nums2[j]);
        j++;
    }

    return result;
}

// Test
console.log(mergeSorted([1, 3, 5], [2, 4, 6]));  // [1, 2, 3, 4, 5, 6]
console.log(mergeSorted([1, 2, 3], [4, 5, 6]));   // [1, 2, 3, 4, 5, 6]
console.log(mergeSorted([], [1, 2]));               // [1, 2]
console.log(mergeSorted([1, 1, 1], [1, 1]));       // [1, 1, 1, 1, 1]
```

## Solution in Python

```python
# Approach 1: Concatenate and Sort - O((n+m) log(n+m)) time
def merge_sorted_simple(nums1, nums2):
    return sorted(nums1 + nums2)

# Approach 2: Two Pointer - O(n + m) time, O(n + m) space
def merge_sorted(nums1, nums2):
    result = []
    i, j = 0, 0  # pointers for nums1 and nums2

    # Compare elements from both arrays
    while i < len(nums1) and j < len(nums2):
        if nums1[i] <= nums2[j]:
            result.append(nums1[i])
            i += 1
        else:
            result.append(nums2[j])
            j += 1

    # Add remaining elements (only one of these loops will execute)
    result.extend(nums1[i:])
    result.extend(nums2[j:])

    return result

# Test
print(merge_sorted([1, 3, 5], [2, 4, 6]))  # [1, 2, 3, 4, 5, 6]
print(merge_sorted([1, 2, 3], [4, 5, 6]))  # [1, 2, 3, 4, 5, 6]
print(merge_sorted([], [1, 2]))              # [1, 2]
```

---

## Walkthrough Example

Two Pointer on `nums1 = [1, 3, 5]`, `nums2 = [2, 4, 6]`:

```
i=0, j=0: nums1[0]=1 vs nums2[0]=2 → 1 < 2  → push 1, i++
           result = [1]

i=1, j=0: nums1[1]=3 vs nums2[0]=2 → 3 > 2  → push 2, j++
           result = [1, 2]

i=1, j=1: nums1[1]=3 vs nums2[1]=4 → 3 < 4  → push 3, i++
           result = [1, 2, 3]

i=2, j=1: nums1[2]=5 vs nums2[1]=4 → 5 > 4  → push 4, j++
           result = [1, 2, 3, 4]

i=2, j=2: nums1[2]=5 vs nums2[2]=6 → 5 < 6  → push 5, i++
           result = [1, 2, 3, 4, 5]

i=3: nums1 exhausted → append remaining nums2: [6]
           result = [1, 2, 3, 4, 5, 6] ✓
```

---

## Complexity Analysis

| Approach           | Time              | Space    |
|-------------------|-------------------|----------|
| Concatenate + Sort | O((n+m) log(n+m)) | O(n + m) |
| Two Pointer        | O(n + m)          | O(n + m) |

---

## Key Takeaways

1. **Two Pointer merge** is the foundation of **Merge Sort** — understand this, and you understand merge sort
2. When input is already sorted, always think "can I take advantage of the sort order?"
3. The pattern: compare heads of both arrays, pick the smaller one, advance that pointer
4. Don't forget to handle the **leftover elements** when one array finishes first
5. Python's `extend()` and slice notation make the "leftover" part cleaner
