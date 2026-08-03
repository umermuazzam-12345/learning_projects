# Lesson 7: Group Anagrams

## Problem Statement

Given an array of strings `strs`, group the **anagrams** together. You can return the answer in any order.

An **anagram** is a word formed by rearranging the letters of another word, using all the original letters exactly once.

### Examples

```
Input:  strs = ["eat", "tea", "tan", "ate", "nat", "bat"]
Output: [["eat", "tea", "ate"], ["tan", "nat"], ["bat"]]

Input:  strs = [""]
Output: [[""]]

Input:  strs = ["a"]
Output: [["a"]]

Input:  strs = ["abc", "bca", "cab", "xyz", "zyx"]
Output: [["abc", "bca", "cab"], ["xyz", "zyx"]]
```

### Constraints

- `1 <= strs.length <= 10^4`
- `0 <= strs[i].length <= 100`
- `strs[i]` consists of lowercase English letters only.

---

## Step-by-Step Approach

### Approach 1: Brute Force -- Compare Every Pair

**Idea:** For each string, compare it to every other string to see if they are anagrams. Group matching strings together.

1. Maintain a list of groups and a visited set.
2. For each unvisited string `strs[i]`, start a new group.
3. For each subsequent unvisited string `strs[j]`, check if `strs[i]` and `strs[j]` are anagrams (by sorting both and comparing).
4. If they match, add `strs[j]` to the current group and mark it visited.

**Time complexity:** O(n^2 * k log k) where n = number of strings, k = max string length. Too slow for large inputs.

---

### Approach 2: Sort as Key (Optimal)

**Key Insight:** Two strings are anagrams if and only if their **sorted versions** are identical.

- `"eat"` sorted -> `"aet"`
- `"tea"` sorted -> `"aet"`
- `"ate"` sorted -> `"aet"`

All three produce the same key `"aet"`, so they belong in the same group.

**Algorithm:**

1. Create an empty hash map where keys are sorted strings and values are lists of original strings.
2. For each string in the input, sort its characters to produce a key.
3. Append the original string to the list stored at that key.
4. Return all the values of the hash map.

---

### Approach 3: Character Count as Key (Optimal, avoids sorting)

**Idea:** Instead of sorting each string (O(k log k)), compute a character frequency signature (O(k)). Two anagrams always have the same frequency signature.

1. For each string, count the frequency of each of the 26 lowercase letters.
2. Encode this as a tuple or string, e.g., `"1#0#0#...#1#0#..."` representing counts of a-z.
3. Use this encoded string as the hash map key.
4. Group strings with the same key.

This avoids the O(k log k) sorting cost, replacing it with O(k).

---

## Solution in JavaScript

### Approach 2: Sort as Key

```javascript
function groupAnagrams(strs) {
  const map = {};

  for (const str of strs) {
    // Sort characters to create the key
    const key = str.split('').sort().join('');

    if (!map[key]) {
      map[key] = [];
    }
    map[key].push(str);
  }

  return Object.values(map);
}
```

### Approach 3: Character Count as Key

```javascript
function groupAnagrams(strs) {
  const map = {};

  for (const str of strs) {
    // Build a frequency array of 26 zeros
    const count = new Array(26).fill(0);
    for (const char of str) {
      count[char.charCodeAt(0) - 97]++;
    }

    // Use the count array as a string key
    const key = count.join('#');

    if (!map[key]) {
      map[key] = [];
    }
    map[key].push(str);
  }

  return Object.values(map);
}
```

---

## Solution in Python

### Approach 2: Sort as Key

```python
from collections import defaultdict

def group_anagrams(strs: list[str]) -> list[list[str]]:
    groups = defaultdict(list)

    for s in strs:
        key = ''.join(sorted(s))
        groups[key].append(s)

    return list(groups.values())
```

### Approach 3: Character Count as Key

```python
from collections import defaultdict

def group_anagrams(strs: list[str]) -> list[list[str]]:
    groups = defaultdict(list)

    for s in strs:
        # Build frequency tuple (hashable, usable as dict key)
        count = [0] * 26
        for char in s:
            count[ord(char) - ord('a')] += 1
        key = tuple(count)
        groups[key].append(s)

    return list(groups.values())
```

---

## Walkthrough Example

**Input:** `strs = ["eat", "tea", "tan", "ate", "nat", "bat"]`

### Using Approach 2 (Sort as Key)

| Step | String | Sorted Key | Map State                                                        |
|------|--------|-----------|------------------------------------------------------------------|
| 1    | "eat"  | "aet"     | { "aet": ["eat"] }                                              |
| 2    | "tea"  | "aet"     | { "aet": ["eat", "tea"] }                                       |
| 3    | "tan"  | "ant"     | { "aet": ["eat", "tea"], "ant": ["tan"] }                       |
| 4    | "ate"  | "aet"     | { "aet": ["eat", "tea", "ate"], "ant": ["tan"] }                |
| 5    | "nat"  | "ant"     | { "aet": ["eat", "tea", "ate"], "ant": ["tan", "nat"] }         |
| 6    | "bat"  | "abt"     | { "aet": ["eat", "tea", "ate"], "ant": ["tan", "nat"], "abt": ["bat"] } |

### Extract values:

```
[["eat", "tea", "ate"], ["tan", "nat"], ["bat"]]
```

**Output matches expected result.**

---

## Complexity Analysis

| Approach              | Time Complexity   | Space Complexity | Notes                                     |
|-----------------------|-------------------|------------------|-------------------------------------------|
| Brute Force (pairs)   | O(n^2 * k log k)  | O(n * k)         | Comparing all pairs, sorting each time    |
| Sort as Key           | O(n * k log k)    | O(n * k)         | Sorting each string once                  |
| Character Count Key   | O(n * k)           | O(n * k)         | No sorting; count frequencies in O(k)     |

**n** = number of strings, **k** = maximum length of a string.

- Both optimal approaches use O(n * k) space to store the hash map and the grouped results.
- The character count approach has a better time complexity constant factor because it avoids sorting, but for small k (short strings), the difference is negligible.

---

## Key Takeaways

1. **Canonical form pattern:** The central idea is transforming each input into a canonical (normalized) form so that equivalent items map to the same key. Sorting is the most intuitive canonical form for anagrams.

2. **Hash map for grouping:** Whenever a problem says "group items by some equivalence," think hash map where the key encodes the equivalence class.

3. **Choosing the right key matters:** Sorting gives O(k log k) per string; character counting gives O(k). In interviews, mention both and explain the tradeoff.

4. **Tuples as dict keys (Python):** Lists are not hashable in Python, so convert the frequency array to a `tuple` before using it as a dictionary key.

5. **`defaultdict` simplifies code:** Using `defaultdict(list)` avoids checking whether a key exists before appending. In JavaScript, the equivalent pattern is `map[key] = map[key] || []`.

6. **Interview tip:** Start by explaining the sorting approach (it is simpler and easier to code correctly), then offer the character-count optimization as a follow-up to show depth.
