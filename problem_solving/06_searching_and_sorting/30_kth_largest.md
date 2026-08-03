# Lesson 30: Find Kth Largest Element

## Problem Statement

Given an integer array `nums` and an integer `k`, return the **kth largest** element in the array.

Note that it is the kth largest element in **sorted order**, not the kth distinct element.

### Examples

```
Input: nums = [3, 2, 1, 5, 6, 4], k = 2
Output: 5
Explanation: Sorted descending: [6, 5, 4, 3, 2, 1]. The 2nd largest is 5.

Input: nums = [3, 2, 3, 1, 2, 4, 5, 5, 6], k = 4
Output: 4
Explanation: Sorted descending: [6, 5, 5, 4, 3, 3, 2, 2, 1]. The 4th largest is 4.

Input: nums = [1], k = 1
Output: 1
```

---

## Step-by-Step Approach

### Approach 1: Sort the Array

1. Sort the array in descending order.
2. Return the element at index `k - 1`.

Simple and correct, but O(n log n) when we only need one element.

### Approach 2: Min-Heap of Size K

Maintain a min-heap of size `k`. The top of the heap is always the kth largest element seen so far.

1. Iterate through the array.
2. Push each element onto the min-heap.
3. If the heap size exceeds `k`, pop the smallest element.
4. After processing all elements, the heap's top is the kth largest.

**Why a min-heap?** We want to keep the k largest elements. A min-heap lets us efficiently discard the smallest of the k candidates.

### Approach 3: QuickSelect (Optimal Average Case)

Based on the partition step from Quick Sort (Lesson 29). Instead of sorting the entire array, we only recurse into the partition that contains the kth largest element.

1. The kth largest element is at index `n - k` in a sorted array.
2. Use the partition function to place a pivot in its final position.
3. If the pivot lands at index `n - k`, we found our answer.
4. If the pivot is to the left of `n - k`, recurse on the right half.
5. If the pivot is to the right of `n - k`, recurse on the left half.

**Key insight:** We discard one half of the array each time (on average), giving O(n) average time. Compare this to Quick Sort which recurses on both halves.

---

## Solution in JavaScript

### Approach 1: Sorting

```javascript
function findKthLargest(nums, k) {
    nums.sort((a, b) => b - a);
    return nums[k - 1];
}
```

### Approach 2: Min-Heap

```javascript
function findKthLargest(nums, k) {
    // Using a simple min-heap implementation
    const heap = new MinHeap();

    for (const num of nums) {
        heap.push(num);
        if (heap.size() > k) {
            heap.pop();  // remove smallest, keep k largest
        }
    }

    return heap.peek();  // smallest of the k largest = kth largest
}

class MinHeap {
    constructor() {
        this.data = [];
    }

    size() { return this.data.length; }
    peek() { return this.data[0]; }

    push(val) {
        this.data.push(val);
        this._bubbleUp(this.data.length - 1);
    }

    pop() {
        const top = this.data[0];
        const last = this.data.pop();
        if (this.data.length > 0) {
            this.data[0] = last;
            this._sinkDown(0);
        }
        return top;
    }

    _bubbleUp(i) {
        while (i > 0) {
            const parent = Math.floor((i - 1) / 2);
            if (this.data[parent] <= this.data[i]) break;
            [this.data[parent], this.data[i]] = [this.data[i], this.data[parent]];
            i = parent;
        }
    }

    _sinkDown(i) {
        const n = this.data.length;
        while (true) {
            let smallest = i;
            const left = 2 * i + 1;
            const right = 2 * i + 2;
            if (left < n && this.data[left] < this.data[smallest]) smallest = left;
            if (right < n && this.data[right] < this.data[smallest]) smallest = right;
            if (smallest === i) break;
            [this.data[smallest], this.data[i]] = [this.data[i], this.data[smallest]];
            i = smallest;
        }
    }
}
```

### Approach 3: QuickSelect

```javascript
function findKthLargest(nums, k) {
    const targetIndex = nums.length - k;
    return quickSelect(nums, 0, nums.length - 1, targetIndex);
}

function quickSelect(arr, start, end, target) {
    if (start === end) return arr[start];

    // Random pivot to avoid worst case
    const randomIdx = start + Math.floor(Math.random() * (end - start + 1));
    [arr[randomIdx], arr[end]] = [arr[end], arr[randomIdx]];

    const pivotIndex = partition(arr, start, end);

    if (pivotIndex === target) {
        return arr[pivotIndex];
    } else if (pivotIndex < target) {
        return quickSelect(arr, pivotIndex + 1, end, target);
    } else {
        return quickSelect(arr, start, pivotIndex - 1, target);
    }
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

---

## Solution in Python

### Approach 1: Sorting

```python
def find_kth_largest(nums: list[int], k: int) -> int:
    nums.sort(reverse=True)
    return nums[k - 1]
```

### Approach 2: Min-Heap

```python
import heapq

def find_kth_largest(nums: list[int], k: int) -> int:
    heap = []

    for num in nums:
        heapq.heappush(heap, num)
        if len(heap) > k:
            heapq.heappop(heap)  # remove smallest

    return heap[0]  # smallest of k largest = kth largest
```

**Even shorter using `heapq.nlargest`:**

```python
def find_kth_largest(nums: list[int], k: int) -> int:
    return heapq.nlargest(k, nums)[-1]
```

### Approach 3: QuickSelect

```python
import random

def find_kth_largest(nums: list[int], k: int) -> int:
    target = len(nums) - k
    return quick_select(nums, 0, len(nums) - 1, target)


def quick_select(arr: list[int], start: int, end: int, target: int) -> int:
    if start == end:
        return arr[start]

    # Random pivot
    random_idx = random.randint(start, end)
    arr[random_idx], arr[end] = arr[end], arr[random_idx]

    pivot_index = partition(arr, start, end)

    if pivot_index == target:
        return arr[pivot_index]
    elif pivot_index < target:
        return quick_select(arr, pivot_index + 1, end, target)
    else:
        return quick_select(arr, start, pivot_index - 1, target)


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

---

## Walkthrough Example

**Input:** `nums = [3, 2, 1, 5, 6, 4]`, `k = 2`

### QuickSelect Trace

Target index = `6 - 2 = 4` (the 2nd largest is at index 4 in a sorted array).

```
Array: [3, 2, 1, 5, 6, 4]
Sorted would be: [1, 2, 3, 4, 5, 6]  (index 4 = 5)

quickSelect(arr, 0, 5, target=4)
  Suppose random pivot selects index 5: pivot = 4
  PARTITION(arr, 0, 5): pivot = 4, i = -1
    j=0: 3 <= 4, i=0, swap(0,0)  [3, 2, 1, 5, 6, 4]
    j=1: 2 <= 4, i=1, swap(1,1)  [3, 2, 1, 5, 6, 4]
    j=2: 1 <= 4, i=2, swap(2,2)  [3, 2, 1, 5, 6, 4]
    j=3: 5 > 4, skip
    j=4: 6 > 4, skip
    Swap pivot into position: swap(3, 5)  [3, 2, 1, 4, 6, 5]
    pivotIndex = 3

  pivotIndex (3) < target (4)
  --> recurse right: quickSelect(arr, 4, 5, target=4)

    Suppose random pivot selects index 5: pivot = 5
    PARTITION(arr, 4, 5): pivot = 5, i = 3
      j=4: 6 > 5, skip
      Swap pivot: swap(4, 5)  [3, 2, 1, 4, 5, 6]
      pivotIndex = 4

    pivotIndex (4) == target (4)
    --> return arr[4] = 5
```

**Result:** `5`

### Min-Heap Trace

```
Process each element, keep heap of size k=2:

  Push 3: heap = [3]
  Push 2: heap = [2, 3]
  Push 1: heap = [1, 3, 2], size=3 > 2, pop min: heap = [2, 3]
  Push 5: heap = [2, 3, 5], size=3 > 2, pop min: heap = [3, 5]
  Push 6: heap = [3, 5, 6], size=3 > 2, pop min: heap = [5, 6]
  Push 4: heap = [4, 6, 5], size=3 > 2, pop min: heap = [5, 6]

  Return heap top = 5
```

---

## Complexity Analysis

| Approach | Time (Average) | Time (Worst) | Space | Notes |
|---|---|---|---|---|
| Sorting | O(n log n) | O(n log n) | O(1) to O(n) | Depends on sort implementation |
| Min-Heap | O(n log k) | O(n log k) | O(k) | Efficient when k is small relative to n |
| QuickSelect | O(n) | O(n^2) | O(1) iterative / O(n) recursive | Random pivot makes worst case extremely unlikely |

**When to use which:**

| Scenario | Best Approach |
|---|---|
| Quick interview answer | Sorting |
| k is much smaller than n | Min-Heap |
| Best average performance | QuickSelect |
| Need guaranteed worst case | Min-Heap or Introselect (median of medians gives O(n) worst case) |

---

## Key Takeaways

1. **"Kth largest" = index `n - k` in sorted order.** Converting the problem to finding an element at a specific index simplifies the logic.
2. **Min-heap of size k is the most practical approach** for interviews -- it is clean, correct, and has predictable performance. Python's `heapq` makes it a one-liner.
3. **QuickSelect is the optimal average-case solution** at O(n), and it directly reuses the partition logic from Quick Sort (Lesson 29). This connection is worth highlighting in interviews.
4. **Random pivot is essential** for QuickSelect to avoid O(n^2) worst case. Always mention this.
5. **QuickSelect modifies the input array.** If you need to preserve the original, make a copy first.
6. **This is LeetCode 215**, one of the most frequently asked interview questions. Interviewers expect you to know at least two approaches and discuss trade-offs.
7. **Follow-up: finding kth largest in a stream** -- use a min-heap of size k. Each new element is processed in O(log k). This is LeetCode 703.
