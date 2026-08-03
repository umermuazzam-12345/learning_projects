# Lesson 9: Intersection of Two Arrays

## Problem Statement

Given two integer arrays `nums1` and `nums2`, return an array of their **intersection**. Each element in the result must be **unique**, and the result can be returned in any order.

### Examples

```
Input:  nums1 = [1, 2, 2, 1], nums2 = [2, 2]
Output: [2]

Input:  nums1 = [4, 9, 5], nums2 = [9, 4, 9, 8, 4]
Output: [4, 9]  (order does not matter)

Input:  nums1 = [1, 2, 3], nums2 = [4, 5, 6]
Output: []

Input:  nums1 = [1], nums2 = [1]
Output: [1]

Input:  nums1 = [3, 3, 3], nums2 = [3]
Output: [3]
```

### Constraints

- `1 <= nums1.length, nums2.length <= 1000`
- `0 <= nums1[i], nums2[i] <= 1000`

---

## Step-by-Step Approach

### Approach 1: Brute Force -- Nested Loops

**Idea:** For each element in `nums1`, scan `nums2` to check if it exists there. Use a result set to avoid duplicates.

1. Create an empty result set.
2. For each element `x` in `nums1`:
   - For each element `y` in `nums2`:
     - If `x === y`, add `x` to the result set and break.
3. Convert the result set to an array and return.

**Time:** O(m * n) where m and n are the lengths of the two arrays.

---

### Approach 2: Sorting + Two Pointers

**Idea:** Sort both arrays, then use two pointers to find common elements in a single linear scan.

1. Sort `nums1` and `nums2`.
2. Initialize pointers `i = 0`, `j = 0` and an empty result set.
3. While `i < nums1.length` and `j < nums2.length`:
   - If `nums1[i] < nums2[j]`, increment `i`.
   - Else if `nums1[i] > nums2[j]`, increment `j`.
   - Else (equal), add the value to the result set, increment both `i` and `j`.
4. Return the result set as an array.

**Time:** O(m log m + n log n) for sorting, plus O(m + n) for the scan.

---

### Approach 3: Hash Set (Optimal)

**Idea:** Convert one array to a set, then iterate through the other array checking for membership.

1. Build a set `set1` from `nums1`.
2. Create an empty result set.
3. For each element in `nums2`:
   - If the element is in `set1`, add it to the result set.
4. Return the result set as an array.

**Why sets?** Set lookup is O(1) on average, so the entire check is O(n) after an O(m) set construction.

**Optimization tip:** Build the set from the smaller array to minimize memory usage.

---

## Solution in JavaScript

### Approach 1: Brute Force

```javascript
function intersection(nums1, nums2) {
  const result = new Set();

  for (const x of nums1) {
    for (const y of nums2) {
      if (x === y) {
        result.add(x);
        break;
      }
    }
  }

  return [...result];
}
```

### Approach 2: Sorting + Two Pointers

```javascript
function intersection(nums1, nums2) {
  nums1.sort((a, b) => a - b);
  nums2.sort((a, b) => a - b);

  const result = new Set();
  let i = 0, j = 0;

  while (i < nums1.length && j < nums2.length) {
    if (nums1[i] < nums2[j]) {
      i++;
    } else if (nums1[i] > nums2[j]) {
      j++;
    } else {
      result.add(nums1[i]);
      i++;
      j++;
    }
  }

  return [...result];
}
```

### Approach 3: Hash Set (Optimal)

```javascript
function intersection(nums1, nums2) {
  const set1 = new Set(nums1);
  const result = new Set();

  for (const num of nums2) {
    if (set1.has(num)) {
      result.add(num);
    }
  }

  return [...result];
}
```

---

## Solution in Python

### Approach 1: Brute Force

```python
def intersection(nums1: list[int], nums2: list[int]) -> list[int]:
    result = set()

    for x in nums1:
        for y in nums2:
            if x == y:
                result.add(x)
                break

    return list(result)
```

### Approach 2: Sorting + Two Pointers

```python
def intersection(nums1: list[int], nums2: list[int]) -> list[int]:
    nums1.sort()
    nums2.sort()

    result = set()
    i, j = 0, 0

    while i < len(nums1) and j < len(nums2):
        if nums1[i] < nums2[j]:
            i += 1
        elif nums1[i] > nums2[j]:
            j += 1
        else:
            result.add(nums1[i])
            i += 1
            j += 1

    return list(result)
```

### Approach 3: Hash Set (Optimal)

```python
def intersection(nums1: list[int], nums2: list[int]) -> list[int]:
    set1 = set(nums1)
    return list(set1 & set(nums2))  # set intersection operator
```

Or written more explicitly:

```python
def intersection(nums1: list[int], nums2: list[int]) -> list[int]:
    set1 = set(nums1)
    result = set()

    for num in nums2:
        if num in set1:
            result.add(num)

    return list(result)
```

---

## Walkthrough Example

**Input:** `nums1 = [4, 9, 5]`, `nums2 = [9, 4, 9, 8, 4]`

### Using Approach 3 (Hash Set)

**Step 1: Build set from nums1**

```
set1 = {4, 9, 5}
```

**Step 2: Iterate through nums2, check membership in set1**

| Element from nums2 | In set1? | result set     |
|---------------------|----------|----------------|
| 9                   | Yes      | {9}            |
| 4                   | Yes      | {9, 4}         |
| 9                   | Yes      | {9, 4}  (already present, no change) |
| 8                   | No       | {9, 4}         |
| 4                   | Yes      | {9, 4}  (already present, no change) |

**Step 3: Convert to array**

```
result = [9, 4]  (or [4, 9] -- order does not matter)
```

**Output: `[4, 9]`**

---

## Complexity Analysis

| Approach              | Time Complexity       | Space Complexity | Notes                                     |
|-----------------------|----------------------|------------------|-------------------------------------------|
| Brute Force           | O(m * n)             | O(min(m, n))     | Nested loops; result set size bounded by smaller array |
| Sorting + Two Pointers| O(m log m + n log n) | O(1)*            | *Excluding the result set and sort space  |
| Hash Set              | O(m + n)             | O(m)             | Build set from nums1, iterate nums2       |

**m** = length of `nums1`, **n** = length of `nums2`.

**Optimization:** Build the set from the smaller array to use O(min(m, n)) space.

---

## Key Takeaways

1. **Sets eliminate duplicates automatically:** The problem asks for unique intersection elements. Using a set for the result handles this without extra logic.

2. **Set membership is O(1):** Converting an array to a set lets you check "does this element exist?" in constant time instead of scanning the array.

3. **Python set operators are powerful:** `set1 & set2` computes the intersection directly. Also available: `|` (union), `-` (difference), `^` (symmetric difference). Know these for interviews.

4. **Two pointers on sorted data:** If the data is already sorted (or sorting is acceptable), two pointers give an efficient solution without extra space for a hash set.

5. **Follow-up -- Intersection with duplicates:** A common variant asks you to return intersection elements as many times as they appear in both arrays (LeetCode 350). For that, use a hash *map* (frequency count) instead of a set, decrementing counts as you find matches.

6. **Interview tip:** Mention the space optimization of building the set from the smaller array. It shows attention to practical efficiency.
