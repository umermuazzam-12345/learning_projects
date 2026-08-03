# Lesson 6: First Non-Repeating Character

## Problem Statement

Given a string `s`, find the **first character** that does not repeat anywhere in the string and return it. If no such character exists, return `null` (or `None` in Python).

This is a classic interview question that tests your ability to use hash maps for frequency counting while preserving order.

### Examples

```
Input:  "leetcode"
Output: "l"
Explanation: 'l' appears only once and is the first such character.

Input:  "aabb"
Output: null
Explanation: Every character repeats.

Input:  "aabbc"
Output: "c"
Explanation: 'a' and 'b' repeat; 'c' is the first (and only) non-repeating character.

Input:  "abcabc"
Output: null
Explanation: All characters appear exactly twice.

Input:  "z"
Output: "z"
Explanation: Single character never repeats.
```

### Constraints

- `1 <= s.length <= 10^5`
- `s` consists of lowercase English letters only.

---

## Step-by-Step Approach

### Approach 1: Brute Force -- Nested Loops

**Idea:** For every character in the string, scan the entire string to check if it appears more than once. Return the first character whose count is exactly 1.

1. Loop through each character at index `i`.
2. For each `i`, loop through the entire string and count how many times `s[i]` appears.
3. If the count is 1, return `s[i]`.
4. If no character qualifies, return `null`.

**Why it works but is slow:** You are doing O(n) work for each of the n characters, leading to O(n^2) time.

---

### Approach 2: Hash Map Frequency Count (Optimal)

**Idea:** Make two passes over the string. In the first pass, build a frequency map. In the second pass, return the first character whose frequency is 1.

1. Create an empty hash map `freq`.
2. **First pass:** iterate through the string. For each character, increment its count in `freq`.
3. **Second pass:** iterate through the string again. For each character, check if `freq[char] === 1`. If so, return that character.
4. If no character has frequency 1, return `null`.

**Why two passes?** The first pass counts; the second pass finds the *first* character (in original order) with count 1. A single pass cannot do both because you do not know a character's final count until you have seen the entire string.

---

### Approach 3: Ordered Hash Map / indexOf + lastIndexOf

**Idea (language-specific trick):** A character is non-repeating if its first occurrence index equals its last occurrence index.

1. For each character in the string, check `indexOf(char) === lastIndexOf(char)`.
2. Return the first character where this is true.

This avoids an explicit hash map but is still O(n^2) in the worst case because `indexOf` / `lastIndexOf` are O(n) each.

---

## Solution in JavaScript

### Approach 1: Brute Force

```javascript
function firstNonRepeatingChar(s) {
  for (let i = 0; i < s.length; i++) {
    let count = 0;
    for (let j = 0; j < s.length; j++) {
      if (s[j] === s[i]) count++;
    }
    if (count === 1) return s[i];
  }
  return null;
}
```

### Approach 2: Hash Map (Optimal)

```javascript
function firstNonRepeatingChar(s) {
  const freq = {};

  // First pass: build frequency map
  for (const char of s) {
    freq[char] = (freq[char] || 0) + 1;
  }

  // Second pass: find first character with frequency 1
  for (const char of s) {
    if (freq[char] === 1) return char;
  }

  return null;
}
```

---

## Solution in Python

### Approach 1: Brute Force

```python
def first_non_repeating_char(s: str) -> str | None:
    for i in range(len(s)):
        count = 0
        for j in range(len(s)):
            if s[j] == s[i]:
                count += 1
        if count == 1:
            return s[i]
    return None
```

### Approach 2: Hash Map (Optimal)

```python
def first_non_repeating_char(s: str) -> str | None:
    freq = {}

    # First pass: build frequency map
    for char in s:
        freq[char] = freq.get(char, 0) + 1

    # Second pass: find first character with frequency 1
    for char in s:
        if freq[char] == 1:
            return char

    return None
```

### Using `collections.Counter`

```python
from collections import Counter

def first_non_repeating_char(s: str) -> str | None:
    freq = Counter(s)
    for char in s:
        if freq[char] == 1:
            return char
    return None
```

---

## Walkthrough Example

**Input:** `s = "leetcode"`

### Step 1: Build frequency map (first pass)

| Character processed | freq map state                                           |
|---------------------|----------------------------------------------------------|
| 'l'                 | { l:1 }                                                  |
| 'e'                 | { l:1, e:1 }                                             |
| 'e'                 | { l:1, e:2 }                                             |
| 't'                 | { l:1, e:2, t:1 }                                        |
| 'c'                 | { l:1, e:2, t:1, c:1 }                                   |
| 'o'                 | { l:1, e:2, t:1, c:1, o:1 }                              |
| 'd'                 | { l:1, e:2, t:1, c:1, o:1, d:1 }                         |
| 'e'                 | { l:1, e:3, t:1, c:1, o:1, d:1 }                         |

### Step 2: Find first non-repeating character (second pass)

| Character checked | freq[char] | Is it 1? | Action       |
|-------------------|-----------|----------|--------------|
| 'l'               | 1         | Yes      | **Return 'l'** |

We stop immediately. **Output: `"l"`**

---

## Complexity Analysis

| Approach                  | Time Complexity | Space Complexity | Notes                                      |
|---------------------------|----------------|------------------|--------------------------------------------|
| Brute Force (nested loop) | O(n^2)         | O(1)             | No extra space, but very slow for large n  |
| Hash Map (two passes)     | O(n)           | O(k)             | k = number of unique characters (at most 26 for lowercase English) |
| indexOf / lastIndexOf     | O(n^2)         | O(1)             | Clean code but hidden O(n) per call        |

**n** = length of the string, **k** = size of the character set.

For lowercase English letters, k <= 26, so space is effectively O(1).

---

## Key Takeaways

1. **Two-pass pattern:** When you need both aggregate information (total count) and positional information (first occurrence), two passes are a natural and efficient approach.

2. **Hash maps turn O(n) lookups into O(1):** Instead of scanning the string for every character, we precompute counts and look them up in constant time.

3. **Order matters:** The second pass must iterate over the original string (not the hash map keys) to preserve the order of first appearance.

4. **Bounded alphabet = O(1) space:** When the character set is fixed (e.g., 26 lowercase letters), the hash map size is bounded by a constant, making space complexity effectively O(1).

5. **Interview tip:** Always mention the two-pass approach clearly. Interviewers want to hear that you understand why a single pass is insufficient -- you cannot determine whether a character repeats until you have seen the entire string.
