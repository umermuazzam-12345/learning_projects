# Lesson 29: Quick Sort

## Problem Statement

Given an array of integers, sort it in ascending order using the **Quick Sort** algorithm.

Quick Sort is a **divide-and-conquer** algorithm that:
1. Picks a **pivot** element.
2. **Partitions** the array so that all elements less than the pivot come before it, and all elements greater come after it.
3. **Recursively sorts** the sub-arrays on each side of the pivot.

### Examples

```
Input:  [10, 7, 8, 9, 1, 5]
Output: [1, 5, 7, 8, 9, 10]

Input:  [3, 6, 8, 10, 1, 2, 1]
Output: [1, 1, 2, 3, 6, 8, 10]

Input:  [1]
Output: [1]

Input:  [5, 4, 3, 2, 1]
Output: [1, 2, 3, 4, 5]
```

---

## Step-by-Step Approach

### Approach 1: Simple Quick Sort (New Arrays)

Create new arrays for elements less than and greater than the pivot. Easy to understand but uses extra space.

1. Pick a pivot (e.g., last element).
2. Create `left` array (elements < pivot), `middle` array (elements == pivot), `right` array (elements > pivot).
3. Recursively sort `left` and `right`.
4. Concatenate: `sort(left) + middle + sort(right)`.

### Approach 2: In-Place Quick Sort with Lomuto Partition -- Optimal

Sorts in-place using O(1) extra space (excluding recursion stack).

**Lomuto Partition Scheme:**

The idea is to maintain a boundary `i` that separates elements smaller than the pivot from elements greater than or equal to the pivot.

1. Choose the **last element** as the pivot.
2. Set `i = start - 1` (boundary of the "less than pivot" region).
3. For each element from `start` to `end - 1`:
   - If the element is less than or equal to the pivot, increment `i` and swap `arr[i]` with `arr[j]`.
4. After the loop, swap `arr[i + 1]` with the pivot (at `end`). Now the pivot is in its final sorted position.
5. Return `i + 1` as the pivot's index.

**Visual of Lomuto partition with pivot = 5:**

```
[10, 7, 8, 9, 1, 5]    pivot = 5, i = -1
 j=0: 10 > 5, skip
 j=1: 7 > 5, skip
 j=2: 8 > 5, skip
 j=3: 9 > 5, skip
 j=4: 1 <= 5, i=0, swap arr[0] and arr[4]
      [1, 7, 8, 9, 10, 5]
Swap pivot into position: swap arr[1] and arr[5]
      [1, 5, 8, 9, 10, 7]
       ^  ^ pivot in correct position (index 1)
      <   >  everything left is smaller, right is larger
```

### Pivot Selection Strategies

| Strategy | Description | Risk |
|---|---|---|
| Last element | Simple, easy to implement | O(n^2) on already-sorted arrays |
| First element | Simple | O(n^2) on already-sorted arrays |
| Median-of-three | Median of first, middle, last | Good balance, avoids worst case on sorted input |
| Random | Pick a random element | Expected O(n log n), hard to trigger worst case |

---

## Solution in JavaScript

### Simple Version (New Arrays)

```javascript
function quickSortSimple(arr) {
    if (arr.length <= 1) return arr;

    const pivot = arr[arr.length - 1];
    const left = [];
    const right = [];
    const middle = [];

    for (const num of arr) {
        if (num < pivot) left.push(num);
        else if (num > pivot) right.push(num);
        else middle.push(num);
    }

    return [...quickSortSimple(left), ...middle, ...quickSortSimple(right)];
}
```

### In-Place Version (Lomuto Partition)

```javascript
function quickSort(arr, start = 0, end = arr.length - 1) {
    if (start >= end) return arr;

    const pivotIndex = partition(arr, start, end);
    quickSort(arr, start, pivotIndex - 1);
    quickSort(arr, pivotIndex + 1, end);

    return arr;
}

function partition(arr, start, end) {
    const pivot = arr[end];
    let i = start - 1;

    for (let j = start; j < end; j++) {
        if (arr[j] <= pivot) {
            i++;
            [arr[i], arr[j]] = [arr[j], arr[i]];
        }
    }

    [arr[i + 1], arr[end]] = [arr[end], arr[i + 1]];
    return i + 1;
}
```

### With Random Pivot

```javascript
function quickSortRandom(arr, start = 0, end = arr.length - 1) {
    if (start >= end) return arr;

    // Randomly pick a pivot and move it to the end
    const randomIdx = start + Math.floor(Math.random() * (end - start + 1));
    [arr[randomIdx], arr[end]] = [arr[end], arr[randomIdx]];

    const pivotIndex = partition(arr, start, end);
    quickSortRandom(arr, start, pivotIndex - 1);
    quickSortRandom(arr, pivotIndex + 1, end);

    return arr;
}
```

---

## Solution in Python

### Simple Version (New Arrays)

```python
def quick_sort_simple(arr: list[int]) -> list[int]:
    if len(arr) <= 1:
        return arr

    pivot = arr[-1]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]

    return quick_sort_simple(left) + middle + quick_sort_simple(right)
```

### In-Place Version (Lomuto Partition)

```python
def quick_sort(arr: list[int], start: int = 0, end: int = None) -> list[int]:
    if end is None:
        end = len(arr) - 1

    if start >= end:
        return arr

    pivot_index = partition(arr, start, end)
    quick_sort(arr, start, pivot_index - 1)
    quick_sort(arr, pivot_index + 1, end)

    return arr


def partition(arr: list[int], start: int, end: int) -> int:
    pivot = arr[end]
    i = start - 1

    for j in range(start, end):
        if arr[j] <= pivot:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]

    arr[i + 1], arr[end] = arr[end], arr[i + 1]
    return i + 1
```

### With Random Pivot

```python
import random

def quick_sort_random(arr: list[int], start: int = 0, end: int = None) -> list[int]:
    if end is None:
        end = len(arr) - 1

    if start >= end:
        return arr

    random_idx = random.randint(start, end)
    arr[random_idx], arr[end] = arr[end], arr[random_idx]

    pivot_index = partition(arr, start, end)
    quick_sort_random(arr, start, pivot_index - 1)
    quick_sort_random(arr, pivot_index + 1, end)

    return arr
```

---

## Walkthrough Example

**Input:** `[10, 7, 8, 9, 1, 5]`

```
quickSort([10, 7, 8, 9, 1, 5], 0, 5)

  PARTITION(arr, 0, 5):  pivot = arr[5] = 5, i = -1
    j=0: arr[0]=10 > 5, skip                    [10, 7, 8, 9, 1, 5]
    j=1: arr[1]=7  > 5, skip                    [10, 7, 8, 9, 1, 5]
    j=2: arr[2]=8  > 5, skip                    [10, 7, 8, 9, 1, 5]
    j=3: arr[3]=9  > 5, skip                    [10, 7, 8, 9, 1, 5]
    j=4: arr[4]=1 <= 5, i=0, swap(0,4)          [1, 7, 8, 9, 10, 5]
    Swap pivot: swap(1, 5)                       [1, 5, 8, 9, 10, 7]
    Pivot index = 1                               ^  ^
                                                  |  pivot is in final position
                                                  sorted

  quickSort([1, 5, 8, 9, 10, 7], 0, 0)  --> base case (single element)

  quickSort([1, 5, 8, 9, 10, 7], 2, 5)
    PARTITION(arr, 2, 5):  pivot = arr[5] = 7, i = 1
      j=2: arr[2]=8  > 7, skip
      j=3: arr[3]=9  > 7, skip
      j=4: arr[4]=10 > 7, skip
      Swap pivot: swap(2, 5)                     [1, 5, 7, 9, 10, 8]
      Pivot index = 2

    quickSort(arr, 2, 1)  --> base case

    quickSort([1, 5, 7, 9, 10, 8], 3, 5)
      PARTITION(arr, 3, 5):  pivot = arr[5] = 8, i = 2
        j=3: arr[3]=9  > 8, skip
        j=4: arr[4]=10 > 8, skip
        Swap pivot: swap(3, 5)                   [1, 5, 7, 8, 10, 9]
        Pivot index = 3

      quickSort(arr, 3, 2)  --> base case

      quickSort([1, 5, 7, 8, 10, 9], 4, 5)
        PARTITION(arr, 4, 5):  pivot = arr[5] = 9, i = 3
          j=4: arr[4]=10 > 9, skip
          Swap pivot: swap(4, 5)                 [1, 5, 7, 8, 9, 10]
          Pivot index = 4

        Both sub-arrays are base cases.
```

**Result:** `[1, 5, 7, 8, 9, 10]`

---

## Complexity Analysis

| Case | Time Complexity | When It Happens |
|---|---|---|
| Best | O(n log n) | Pivot always splits array roughly in half |
| Average | O(n log n) | Random or varied input |
| Worst | O(n^2) | Pivot is always the smallest or largest element (e.g., already sorted array with last-element pivot) |

| Aspect | Value | Notes |
|---|---|---|
| Space (in-place) | O(log n) average | Recursion call stack |
| Space (worst case) | O(n) | Degenerate recursion on sorted input |
| Stable? | No | Swapping can change relative order of equal elements |

**Comparison with Merge Sort:**

| Property | Quick Sort | Merge Sort |
|---|---|---|
| Average time | O(n log n) | O(n log n) |
| Worst time | O(n^2) | O(n log n) |
| Extra space | O(log n) | O(n) |
| Stable | No | Yes |
| In-place | Yes | No (standard version) |
| Cache performance | Better (sequential access) | Worse (needs temp arrays) |

---

## Key Takeaways

1. **Quick Sort is the most widely used sorting algorithm in practice** -- it is typically faster than Merge Sort due to better cache locality and lower constant factors, despite having a worse theoretical worst case.
2. **Lomuto partition is the easiest to understand and implement.** Hoare partition is slightly more efficient but harder to code correctly. Lomuto is the standard for interviews.
3. **Random pivot selection avoids the worst case** on practically all inputs. Always mention this optimization in interviews.
4. **Quick Sort is NOT stable.** If stability matters, use Merge Sort.
5. **The worst case O(n^2) occurs on already-sorted input** when using first/last element as pivot. This is a classic interview follow-up question.
6. **The partition function is reusable** -- it is the basis for the QuickSelect algorithm (Lesson 30) to find the kth largest/smallest element in O(n) average time.
7. **In-place sorting with O(log n) stack space** makes Quick Sort the better choice when memory is constrained.
