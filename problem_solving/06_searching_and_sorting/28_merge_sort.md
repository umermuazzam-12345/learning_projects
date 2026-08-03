# Lesson 28: Merge Sort

## Problem Statement

Given an array of integers, sort it in ascending order using the **Merge Sort** algorithm.

Merge Sort is a **divide-and-conquer** algorithm that:
1. **Divides** the array into two halves.
2. **Recursively sorts** each half.
3. **Merges** the two sorted halves into one sorted array.

This connects directly to Lesson 5 (Merge Two Sorted Lists/Arrays) -- the merge step is the same fundamental operation.

### Examples

```
Input:  [38, 27, 43, 3, 9, 82, 10]
Output: [3, 9, 10, 27, 38, 43, 82]

Input:  [5, 2, 4, 7, 1, 3, 2, 6]
Output: [1, 2, 2, 3, 4, 5, 6, 7]

Input:  [1]
Output: [1]

Input:  []
Output: []
```

---

## Step-by-Step Approach

### Approach 1: Brute Force (Selection / Bubble Sort)

Repeatedly find the minimum and place it. O(n^2). Not using divide-and-conquer.

### Approach 2: Merge Sort (Divide and Conquer)

**Phase 1 -- Divide:**
Split the array in half recursively until each sub-array has 0 or 1 elements (which is inherently sorted).

**Phase 2 -- Merge (Conquer):**
Merge pairs of sorted sub-arrays back together using two pointers, producing larger sorted sub-arrays, until the entire array is sorted.

**Visual breakdown of recursive splitting:**

```
                [38, 27, 43, 3, 9, 82, 10]
                /                          \
        [38, 27, 43]                [3, 9, 82, 10]
        /          \                /              \
    [38]        [27, 43]       [3, 9]          [82, 10]
                /     \        /    \           /      \
             [27]    [43]    [3]   [9]       [82]    [10]
```

**Merging back up:**

```
             [27]    [43]    [3]   [9]       [82]    [10]
                \     /        \    /           \      /
             [27, 43]          [3, 9]          [10, 82]
        \          /                \              /
        [27, 38, 43]                [3, 9, 10, 82]
                \                          /
                [3, 9, 10, 27, 38, 43, 82]
```

### The Merge Step (detailed)

Given two sorted arrays, merge them into one sorted array:

1. Use two pointers, one for each array, starting at index 0.
2. Compare the elements at both pointers.
3. Take the smaller one and advance that pointer.
4. When one array is exhausted, append the remainder of the other.

This runs in O(n) time and O(n) space for the merged result.

---

## Solution in JavaScript

```javascript
function mergeSort(arr) {
    if (arr.length <= 1) return arr;

    const mid = Math.floor(arr.length / 2);
    const left = mergeSort(arr.slice(0, mid));
    const right = mergeSort(arr.slice(mid));

    return merge(left, right);
}

function merge(left, right) {
    const result = [];
    let i = 0;
    let j = 0;

    while (i < left.length && j < right.length) {
        if (left[i] <= right[j]) {
            result.push(left[i]);
            i++;
        } else {
            result.push(right[j]);
            j++;
        }
    }

    // Append remaining elements
    while (i < left.length) {
        result.push(left[i]);
        i++;
    }
    while (j < right.length) {
        result.push(right[j]);
        j++;
    }

    return result;
}
```

### In-Place Version (sorts array directly)

```javascript
function mergeSortInPlace(arr, start = 0, end = arr.length - 1) {
    if (start >= end) return;

    const mid = Math.floor((start + end) / 2);
    mergeSortInPlace(arr, start, mid);
    mergeSortInPlace(arr, mid + 1, end);
    mergeInPlace(arr, start, mid, end);
}

function mergeInPlace(arr, start, mid, end) {
    const left = arr.slice(start, mid + 1);
    const right = arr.slice(mid + 1, end + 1);

    let i = 0, j = 0, k = start;

    while (i < left.length && j < right.length) {
        if (left[i] <= right[j]) {
            arr[k++] = left[i++];
        } else {
            arr[k++] = right[j++];
        }
    }
    while (i < left.length) arr[k++] = left[i++];
    while (j < right.length) arr[k++] = right[j++];
}
```

---

## Solution in Python

```python
def merge_sort(arr: list[int]) -> list[int]:
    if len(arr) <= 1:
        return arr

    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])

    return merge(left, right)


def merge(left: list[int], right: list[int]) -> list[int]:
    result = []
    i = j = 0

    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    result.extend(left[i:])
    result.extend(right[j:])
    return result
```

### In-Place Version

```python
def merge_sort_in_place(arr: list[int], start: int = 0, end: int = None) -> None:
    if end is None:
        end = len(arr) - 1

    if start >= end:
        return

    mid = (start + end) // 2
    merge_sort_in_place(arr, start, mid)
    merge_sort_in_place(arr, mid + 1, end)
    merge_in_place(arr, start, mid, end)


def merge_in_place(arr: list[int], start: int, mid: int, end: int) -> None:
    left = arr[start:mid + 1]
    right = arr[mid + 1:end + 1]

    i = j = 0
    k = start

    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            arr[k] = left[i]
            i += 1
        else:
            arr[k] = right[j]
            j += 1
        k += 1

    while i < len(left):
        arr[k] = left[i]
        i += 1
        k += 1

    while j < len(right):
        arr[k] = right[j]
        j += 1
        k += 1
```

---

## Walkthrough Example

**Input:** `[38, 27, 43, 3]`

```
DIVIDE phase:
  mergeSort([38, 27, 43, 3])
    mid = 2
    left  = mergeSort([38, 27])
      mid = 1
      left  = mergeSort([38])  --> [38]  (base case)
      right = mergeSort([27])  --> [27]  (base case)
      merge([38], [27]):
        i=0, j=0: 27 < 38 --> take 27, j=1
        right exhausted, append [38]
        result = [27, 38]
    right = mergeSort([43, 3])
      mid = 1
      left  = mergeSort([43])  --> [43]  (base case)
      right = mergeSort([3])   --> [3]   (base case)
      merge([43], [3]):
        i=0, j=0: 3 < 43 --> take 3, j=1
        right exhausted, append [43]
        result = [3, 43]

MERGE phase (final):
  merge([27, 38], [3, 43]):
    i=0, j=0: 3 < 27  --> take 3,  j=1    result = [3]
    i=0, j=1: 27 < 43 --> take 27, i=1    result = [3, 27]
    i=1, j=1: 38 < 43 --> take 38, i=2    result = [3, 27, 38]
    left exhausted, append [43]             result = [3, 27, 38, 43]
```

**Result:** `[3, 27, 38, 43]`

---

## Complexity Analysis

| Aspect | Complexity | Explanation |
|---|---|---|
| Time (all cases) | O(n log n) | log n levels of recursion, O(n) work per level for merging |
| Space (standard) | O(n) | Temporary arrays created during merge |
| Space (in-place variant) | O(n) | Still needs temp arrays for merge step; O(log n) for call stack |
| Stable? | Yes | Equal elements maintain their relative order (`<=` in merge) |

**Why O(n log n) always?** Unlike Quick Sort, Merge Sort always splits exactly in half, so the recursion tree is always log n levels deep. Each level processes all n elements during merging. This gives a guaranteed O(n log n) regardless of input.

---

## Key Takeaways

1. **Divide and conquer:** Break the problem in half, solve each half, combine. This pattern appears everywhere in CS.
2. **The merge step is the core operation.** If you understand merging two sorted arrays (Lesson 5), you understand the hardest part of merge sort.
3. **Merge sort is stable** -- equal elements keep their original relative order. This matters when sorting objects by multiple keys.
4. **Guaranteed O(n log n)** -- unlike Quick Sort, there is no worst case degradation. This makes it the preferred choice when worst-case guarantees matter.
5. **The trade-off is space.** Merge sort needs O(n) extra space. This is why Quick Sort is often preferred in practice for in-memory sorting (it sorts in-place).
6. **Merge sort is naturally suited for linked lists** -- the merge step can be done in O(1) extra space with linked lists since you only rearrange pointers.
7. **External sorting** (sorting data that does not fit in memory) is based on merge sort because it accesses data sequentially rather than randomly.
