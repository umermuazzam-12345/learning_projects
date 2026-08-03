# Lesson 10: Count Character Frequency

## Problem Statement

Given a string `s`, count the number of occurrences of each character and return the result as a hash map (object/dictionary) where keys are characters and values are their counts.

This is a foundational pattern that appears as a building block in many interview problems (anagrams, palindrome checks, minimum window substring, etc.).

### Examples

```
Input:  "hello"
Output: { h: 1, e: 1, l: 2, o: 1 }

Input:  "aabbcc"
Output: { a: 2, b: 2, c: 2 }

Input:  "mississippi"
Output: { m: 1, i: 4, s: 4, p: 2 }

Input:  "a"
Output: { a: 1 }

Input:  ""
Output: {}
```

### Constraints

- `0 <= s.length <= 10^5`
- `s` consists of lowercase English letters (or extend to any characters).

---

## Step-by-Step Approach

### Approach 1: Brute Force -- Count Each Unique Character

**Idea:** First find all unique characters, then count each one by scanning the entire string.

1. Build a set of unique characters from `s`.
2. For each unique character `c`, loop through the entire string counting occurrences.
3. Store the count in a result map.

This works but scans the string multiple times -- once per unique character.

---

### Approach 2: Single Pass with Hash Map (Optimal)

**Idea:** Iterate through the string once. For each character, look it up in the hash map and increment its count (initialize to 0 if not present).

1. Create an empty hash map `freq`.
2. For each character `c` in the string:
   - If `c` is in `freq`, increment `freq[c]` by 1.
   - Otherwise, set `freq[c] = 1`.
3. Return `freq`.

This is the standard pattern. One pass, one hash map, done.

---

### Approach 3: Fixed-Size Array (When character set is known)

**Idea:** If the input only contains lowercase English letters, use an array of size 26 instead of a hash map.

1. Create an array `count` of 26 zeros.
2. For each character `c`, increment `count[c - 'a']`.
3. Convert to a map if needed, skipping entries with count 0.

Slightly faster in practice due to array access being cheaper than hash lookups.

---

## Solution in JavaScript

### Approach 1: Brute Force

```javascript
function charFrequency(s) {
  const unique = new Set(s);
  const freq = {};

  for (const c of unique) {
    let count = 0;
    for (const ch of s) {
      if (ch === c) count++;
    }
    freq[c] = count;
  }

  return freq;
}
```

### Approach 2: Single Pass with Hash Map (Optimal)

```javascript
function charFrequency(s) {
  const freq = {};

  for (const char of s) {
    freq[char] = (freq[char] || 0) + 1;
  }

  return freq;
}
```

### Approach 3: Fixed-Size Array

```javascript
function charFrequency(s) {
  const count = new Array(26).fill(0);

  for (const char of s) {
    count[char.charCodeAt(0) - 97]++;
  }

  // Convert to object
  const freq = {};
  for (let i = 0; i < 26; i++) {
    if (count[i] > 0) {
      freq[String.fromCharCode(i + 97)] = count[i];
    }
  }

  return freq;
}
```

### Bonus: Finding the Most Frequent Character

```javascript
function mostFrequentChar(s) {
  const freq = {};
  for (const char of s) {
    freq[char] = (freq[char] || 0) + 1;
  }

  let maxChar = null;
  let maxCount = 0;
  for (const [char, count] of Object.entries(freq)) {
    if (count > maxCount) {
      maxCount = count;
      maxChar = char;
    }
  }

  return maxChar;
}
```

---

## Solution in Python

### Approach 1: Brute Force

```python
def char_frequency(s: str) -> dict[str, int]:
    unique = set(s)
    freq = {}

    for c in unique:
        count = 0
        for ch in s:
            if ch == c:
                count += 1
        freq[c] = count

    return freq
```

### Approach 2: Single Pass with Hash Map (Optimal)

```python
def char_frequency(s: str) -> dict[str, int]:
    freq = {}

    for char in s:
        freq[char] = freq.get(char, 0) + 1

    return freq
```

### Using `collections.Counter` (Pythonic)

```python
from collections import Counter

def char_frequency(s: str) -> dict[str, int]:
    return dict(Counter(s))
```

### Using `defaultdict`

```python
from collections import defaultdict

def char_frequency(s: str) -> dict[str, int]:
    freq = defaultdict(int)

    for char in s:
        freq[char] += 1

    return dict(freq)
```

### Approach 3: Fixed-Size Array

```python
def char_frequency(s: str) -> dict[str, int]:
    count = [0] * 26

    for char in s:
        count[ord(char) - ord('a')] += 1

    return {chr(i + ord('a')): c for i, c in enumerate(count) if c > 0}
```

---

## Walkthrough Example

**Input:** `s = "mississippi"`

### Using Approach 2 (Single Pass)

| Step | Char | Action                        | freq state                              |
|------|------|-------------------------------|-----------------------------------------|
| 1    | 'm'  | Not in freq, set to 1        | { m:1 }                                 |
| 2    | 'i'  | Not in freq, set to 1        | { m:1, i:1 }                            |
| 3    | 's'  | Not in freq, set to 1        | { m:1, i:1, s:1 }                       |
| 4    | 's'  | In freq (1), increment to 2  | { m:1, i:1, s:2 }                       |
| 5    | 'i'  | In freq (1), increment to 2  | { m:1, i:2, s:2 }                       |
| 6    | 's'  | In freq (2), increment to 3  | { m:1, i:2, s:3 }                       |
| 7    | 's'  | In freq (3), increment to 4  | { m:1, i:2, s:4 }                       |
| 8    | 'i'  | In freq (2), increment to 3  | { m:1, i:3, s:4 }                       |
| 9    | 'p'  | Not in freq, set to 1        | { m:1, i:3, s:4, p:1 }                  |
| 10   | 'p'  | In freq (1), increment to 2  | { m:1, i:3, s:4, p:2 }                  |
| 11   | 'i'  | In freq (3), increment to 4  | { m:1, i:4, s:4, p:2 }                  |

**Output:** `{ m: 1, i: 4, s: 4, p: 2 }`

---

## Complexity Analysis

| Approach                | Time Complexity | Space Complexity | Notes                                           |
|-------------------------|----------------|------------------|-------------------------------------------------|
| Brute Force (per char)  | O(n * k)       | O(k)             | k = unique characters; scans string k times     |
| Single Pass Hash Map    | O(n)           | O(k)             | One pass; k <= 26 for lowercase English         |
| Fixed-Size Array        | O(n)           | O(1)             | Array of 26 is constant space                   |

**n** = length of the string, **k** = number of unique characters.

---

## Key Takeaways

1. **This is the most fundamental hash map pattern:** Nearly every frequency-based interview problem starts with building a character (or element) frequency map. Master this pattern cold.

2. **The idiom `freq[char] = freq.get(char, 0) + 1`:** This one-liner handles both "key exists" and "key is new" cases. In JavaScript, the equivalent is `freq[char] = (freq[char] || 0) + 1`. These are worth memorizing.

3. **`Counter` is your friend in Python:** `collections.Counter` does exactly this in one call. It also supports arithmetic: `Counter("aab") - Counter("ab")` gives `Counter({'a': 1})`.

4. **Building block for harder problems:** Character frequency maps are used in:
   - Valid anagram (Lesson 8)
   - Group anagrams (Lesson 7)
   - First non-repeating character (Lesson 6)
   - Minimum window substring
   - Longest substring without repeating characters
   - Permutation in string

5. **`defaultdict(int)` vs `dict.get()`:** Both avoid `KeyError`. `defaultdict(int)` is cleaner when you only need incrementing. `dict.get(key, default)` is more flexible and does not mutate the dict on missing keys.

6. **Interview tip:** When you encounter a problem that involves comparing character distributions, the first thing you should say is "I will build a frequency map." This signals to the interviewer that you recognize the pattern immediately.
