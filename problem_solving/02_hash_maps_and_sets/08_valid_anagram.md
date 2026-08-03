# Lesson 8: Valid Anagram

## Problem Statement

Given two strings `s` and `t`, return `true` if `t` is an anagram of `s`, and `false` otherwise.

An **anagram** is a word formed by rearranging the letters of another word, using all the original letters exactly once.

### Examples

```
Input:  s = "anagram", t = "nagaram"
Output: true

Input:  s = "rat", t = "car"
Output: false

Input:  s = "listen", t = "silent"
Output: true

Input:  s = "hello", t = "world"
Output: false

Input:  s = "a", t = "a"
Output: true

Input:  s = "ab", t = "a"
Output: false
Explanation: Different lengths means they cannot be anagrams.
```

### Constraints

- `1 <= s.length, t.length <= 5 * 10^4`
- `s` and `t` consist of lowercase English letters.

---

## Step-by-Step Approach

### Approach 1: Sorting

**Idea:** If two strings are anagrams, sorting both of them produces the same string.

1. If `s` and `t` have different lengths, return `false` immediately.
2. Sort both strings.
3. Compare the sorted results. If equal, return `true`; otherwise `false`.

Simple and correct, but the sorting step costs O(n log n).

---

### Approach 2: Hash Map -- Frequency Comparison (Optimal)

**Idea:** Two strings are anagrams if and only if every character appears the same number of times in both.

1. If `s` and `t` have different lengths, return `false`.
2. Build a frequency map from `s` (increment counts).
3. Iterate over `t` and decrement counts in the same map.
4. If any count goes below zero, return `false` -- `t` has a character that `s` does not have (or has more of it).
5. If you finish without issues, return `true`.

**Why this works with a single map:** Since we already checked that the lengths are equal, if all decrements stay non-negative, the two strings must have identical character distributions.

---

### Approach 3: Fixed-Size Array (Optimal, constant space variant)

**Idea:** Since the character set is limited to 26 lowercase letters, use an integer array of size 26 instead of a hash map. This is functionally identical to Approach 2 but uses a plain array for speed.

1. Create an array `count` of 26 zeros.
2. For each character in `s`, increment `count[char - 'a']`.
3. For each character in `t`, decrement `count[char - 'a']`.
4. If all entries in `count` are zero, return `true`; otherwise `false`.

---

## Solution in JavaScript

### Approach 1: Sorting

```javascript
function isAnagram(s, t) {
  if (s.length !== t.length) return false;
  return s.split('').sort().join('') === t.split('').sort().join('');
}
```

### Approach 2: Hash Map

```javascript
function isAnagram(s, t) {
  if (s.length !== t.length) return false;

  const freq = {};

  // Count characters in s
  for (const char of s) {
    freq[char] = (freq[char] || 0) + 1;
  }

  // Subtract characters in t
  for (const char of t) {
    if (!freq[char]) return false;  // char missing or count already zero
    freq[char]--;
  }

  return true;
}
```

### Approach 3: Fixed-Size Array

```javascript
function isAnagram(s, t) {
  if (s.length !== t.length) return false;

  const count = new Array(26).fill(0);

  for (let i = 0; i < s.length; i++) {
    count[s.charCodeAt(i) - 97]++;
    count[t.charCodeAt(i) - 97]--;
  }

  return count.every(c => c === 0);
}
```

---

## Solution in Python

### Approach 1: Sorting

```python
def is_anagram(s: str, t: str) -> bool:
    if len(s) != len(t):
        return False
    return sorted(s) == sorted(t)
```

### Approach 2: Hash Map

```python
def is_anagram(s: str, t: str) -> bool:
    if len(s) != len(t):
        return False

    freq = {}

    for char in s:
        freq[char] = freq.get(char, 0) + 1

    for char in t:
        if char not in freq or freq[char] == 0:
            return False
        freq[char] -= 1

    return True
```

### Using `collections.Counter` (Pythonic)

```python
from collections import Counter

def is_anagram(s: str, t: str) -> bool:
    return Counter(s) == Counter(t)
```

### Approach 3: Fixed-Size Array

```python
def is_anagram(s: str, t: str) -> bool:
    if len(s) != len(t):
        return False

    count = [0] * 26

    for cs, ct in zip(s, t):
        count[ord(cs) - ord('a')] += 1
        count[ord(ct) - ord('a')] -= 1

    return all(c == 0 for c in count)
```

---

## Walkthrough Example

**Input:** `s = "anagram"`, `t = "nagaram"`

### Using Approach 2 (Hash Map with single map)

**Length check:** Both strings have length 7. Proceed.

**Step 1: Build frequency map from `s = "anagram"`**

| Char | Action    | freq                                      |
|------|-----------|--------------------------------------------|
| 'a'  | +1        | { a:1 }                                    |
| 'n'  | +1        | { a:1, n:1 }                               |
| 'a'  | +1        | { a:2, n:1 }                               |
| 'g'  | +1        | { a:2, n:1, g:1 }                          |
| 'r'  | +1        | { a:2, n:1, g:1, r:1 }                     |
| 'a'  | +1        | { a:3, n:1, g:1, r:1 }                     |
| 'm'  | +1        | { a:3, n:1, g:1, r:1, m:1 }               |

**Step 2: Decrement using `t = "nagaram"`**

| Char | freq[char] before | Action | freq[char] after | Valid? |
|------|-------------------|--------|------------------|--------|
| 'n'  | 1                 | -1     | 0                | Yes    |
| 'a'  | 3                 | -1     | 2                | Yes    |
| 'g'  | 1                 | -1     | 0                | Yes    |
| 'a'  | 2                 | -1     | 1                | Yes    |
| 'r'  | 1                 | -1     | 0                | Yes    |
| 'a'  | 1                 | -1     | 0                | Yes    |
| 'm'  | 1                 | -1     | 0                | Yes    |

All decrements stayed non-negative. **Output: `true`**

---

## Complexity Analysis

| Approach          | Time Complexity | Space Complexity | Notes                                          |
|-------------------|----------------|------------------|-------------------------------------------------|
| Sorting           | O(n log n)     | O(n)             | Sorting dominates; space depends on sort impl.  |
| Hash Map          | O(n)           | O(k)             | k = unique characters (at most 26)             |
| Fixed-Size Array  | O(n)           | O(1)             | Array of 26 integers is constant space          |

**n** = length of the strings, **k** = character set size.

---

## Key Takeaways

1. **Early termination on length:** If the two strings have different lengths, they cannot be anagrams. This is a free O(1) check that avoids unnecessary work.

2. **Single map, increment/decrement pattern:** You do not need two separate frequency maps. Build one from `s`, then decrement while scanning `t`. This is a common interview pattern for comparing two collections.

3. **Sorting is the simplest solution:** When explaining your thought process, start with sorting. It is easy to code and easy to reason about correctness. Then optimize to O(n) with the hash map approach.

4. **`Counter` equality in Python:** `Counter(s) == Counter(t)` is the most concise solution. Know it for interviews, but also be ready to implement the manual version.

5. **Fixed array vs. hash map:** For a known, small character set, a fixed array is faster in practice (no hashing overhead). Mention this optimization in interviews to show awareness of constant factors.

6. **Follow-up question:** "What if the inputs can contain Unicode characters?" Then the fixed-size array approach does not work; you must use a hash map. Be ready for this extension.
