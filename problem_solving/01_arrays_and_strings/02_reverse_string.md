# Lesson 2: Reverse a String

## Problem Statement

Write a function that reverses a string.

### Examples

```
Input:  "hello"
Output: "olleh"

Input:  "JavaScript"
Output: "tpircSavaJ"
```

---

## Step-by-Step Approach

### Approach 1: Two Pointer Technique

1. Convert the string to an array (strings are immutable in most languages)
2. Place one pointer at the start (`left = 0`) and one at the end (`right = length - 1`)
3. Swap the characters at `left` and `right`
4. Move `left` forward and `right` backward
5. Repeat until the pointers meet in the middle
6. Join the array back into a string

### Approach 2: Built-in Methods

1. Split the string into an array of characters
2. Reverse the array
3. Join back into a string

### Approach 3: Build from End

1. Create an empty result string
2. Loop through the original string from the last character to the first
3. Append each character to the result

---

## Solution in JavaScript

```javascript
// Approach 1: Two Pointer - O(n) time, O(n) space
function reverseStringTwoPointer(str) {
    const chars = str.split(''); // convert to array
    let left = 0;
    let right = chars.length - 1;

    while (left < right) {
        // Swap characters
        [chars[left], chars[right]] = [chars[right], chars[left]];
        left++;
        right--;
    }

    return chars.join('');
}

// Approach 2: Built-in Methods - O(n) time, O(n) space
function reverseStringBuiltIn(str) {
    return str.split('').reverse().join('');
}

// Approach 3: Build from End - O(n) time, O(n) space
function reverseStringLoop(str) {
    let result = '';
    for (let i = str.length - 1; i >= 0; i--) {
        result += str[i];
    }
    return result;
}

// Test
console.log(reverseStringTwoPointer("hello"));     // "olleh"
console.log(reverseStringBuiltIn("JavaScript"));    // "tpircSavaJ"
console.log(reverseStringLoop("interview"));        // "weivretni"
```

## Solution in Python

```python
# Approach 1: Two Pointer - O(n) time, O(n) space
def reverse_string_two_pointer(s):
    chars = list(s)  # convert to list (strings are immutable in Python)
    left, right = 0, len(chars) - 1

    while left < right:
        # Swap characters
        chars[left], chars[right] = chars[right], chars[left]
        left += 1
        right -= 1

    return ''.join(chars)

# Approach 2: Slicing (Pythonic) - O(n) time, O(n) space
def reverse_string_slice(s):
    return s[::-1]

# Approach 3: Built-in reversed() - O(n) time, O(n) space
def reverse_string_builtin(s):
    return ''.join(reversed(s))

# Approach 4: Build from End - O(n) time, O(n) space
def reverse_string_loop(s):
    result = ''
    for i in range(len(s) - 1, -1, -1):
        result += s[i]
    return result

# Test
print(reverse_string_two_pointer("hello"))   # "olleh"
print(reverse_string_slice("JavaScript"))     # "tpircSavaJ"
print(reverse_string_builtin("interview"))    # "weivretni"
```

---

## Walkthrough Example

Two Pointer on `"hello"`:

```
Initial: ['h', 'e', 'l', 'l', 'o']
          L                    R

Step 1:  ['o', 'e', 'l', 'l', 'h']   swap h↔o
              L              R

Step 2:  ['o', 'l', 'l', 'e', 'h']   swap e↔l
                  L      R

Step 3:  left (2) == right (2) → STOP

Result: "olleh" ✓
```

---

## Complexity Analysis

| Approach        | Time  | Space |
|----------------|-------|-------|
| Two Pointer     | O(n)  | O(n)  |
| Built-in        | O(n)  | O(n)  |
| Build from End  | O(n)  | O(n)  |

All approaches are O(n) because we must visit each character at least once.

---

## Key Takeaways

1. **Two Pointer** is a fundamental technique — it shows up in many string and array problems
2. In interviews, know the manual approach (two pointer) even if built-ins exist — interviewers want to see your thinking
3. Strings are **immutable** in both JavaScript and Python — you must convert to an array/list to swap in place
4. Python's `[::-1]` slice is the most Pythonic way but explain you know the algorithm behind it
