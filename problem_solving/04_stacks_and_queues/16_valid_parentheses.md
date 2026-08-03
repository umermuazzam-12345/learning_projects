# Lesson 16: Valid Parentheses

## Problem Statement

Given a string `s` containing just the characters `'('`, `')'`, `'{'`, `'}'`, `'['` and `']'`, determine if the input string is valid.

An input string is valid if:

1. Open brackets must be closed by the same type of brackets.
2. Open brackets must be closed in the correct order.
3. Every close bracket has a corresponding open bracket of the same type.

### Examples

```
Input: s = "()"
Output: true

Input: s = "()[]{}"
Output: true

Input: s = "(]"
Output: false

Input: s = "([)]"
Output: false

Input: s = "{[]}"
Output: true

Input: s = ""
Output: true
```

**Constraints:**
- `0 <= s.length <= 10^4`
- `s` consists of parentheses only: `'()[]{}'`

## Step-by-Step Approach

### Approach 1: Stack (Optimal)

1. Create a stack to hold opening brackets.
2. Create a mapping from closing brackets to their corresponding opening brackets.
3. Iterate through each character in the string:
   - If the character is an opening bracket (`(`, `{`, `[`), push it onto the stack.
   - If the character is a closing bracket, check:
     - If the stack is empty, return `false` (no matching opener).
     - Pop the top of the stack and check if it matches the expected opening bracket.
     - If it does not match, return `false`.
4. After processing all characters, return `true` only if the stack is empty (all openers were matched).

**Why a stack?** Brackets follow a Last-In-First-Out (LIFO) pattern. The most recently opened bracket must be the first one closed.

### Approach 2: String Replacement (Brute Force)

1. Repeatedly scan the string for adjacent matching pairs: `()`, `{}`, `[]`.
2. Remove each pair found.
3. Repeat until no more pairs can be removed.
4. If the string is empty, it was valid. Otherwise, it was not.

This approach is simpler to understand but far less efficient.

## Solution in JavaScript

### Approach 1: Stack

```javascript
function isValid(s) {
  const stack = [];
  const map = {
    ')': '(',
    '}': '{',
    ']': '['
  };

  for (const char of s) {
    if (char === '(' || char === '{' || char === '[') {
      stack.push(char);
    } else {
      if (stack.length === 0 || stack[stack.length - 1] !== map[char]) {
        return false;
      }
      stack.pop();
    }
  }

  return stack.length === 0;
}
```

### Approach 2: String Replacement

```javascript
function isValidBrute(s) {
  while (s.includes('()') || s.includes('{}') || s.includes('[]')) {
    s = s.replace('()', '').replace('{}', '').replace('[]', '');
  }
  return s.length === 0;
}
```

## Solution in Python

### Approach 1: Stack

```python
def is_valid(s: str) -> bool:
    stack = []
    mapping = {')': '(', '}': '{', ']': '['}

    for char in s:
        if char in mapping:
            if not stack or stack[-1] != mapping[char]:
                return False
            stack.pop()
        else:
            stack.append(char)

    return len(stack) == 0
```

### Approach 2: String Replacement

```python
def is_valid_brute(s: str) -> bool:
    while '()' in s or '{}' in s or '[]' in s:
        s = s.replace('()', '').replace('{}', '').replace('[]', '')
    return len(s) == 0
```

## Walkthrough Example

**Input:** `s = "{[()]}"`

Using Approach 1 (Stack):

```
Step 1: char = '{'
        '{' is an opening bracket -> push onto stack
        Stack: ['{']

Step 2: char = '['
        '[' is an opening bracket -> push onto stack
        Stack: ['{', '[']

Step 3: char = '('
        '(' is an opening bracket -> push onto stack
        Stack: ['{', '[', '(']

Step 4: char = ')'
        ')' is a closing bracket -> map[')'] = '('
        Stack top is '(' which matches -> pop
        Stack: ['{', '[']

Step 5: char = ']'
        ']' is a closing bracket -> map[']'] = '['
        Stack top is '[' which matches -> pop
        Stack: ['{']

Step 6: char = '}'
        '}' is a closing bracket -> map['}'] = '{'
        Stack top is '{' which matches -> pop
        Stack: []

All characters processed. Stack is empty -> return true
```

**Input:** `s = "([)]"`

```
Step 1: char = '(' -> push
        Stack: ['(']

Step 2: char = '[' -> push
        Stack: ['(', '[']

Step 3: char = ')'
        ')' is a closing bracket -> map[')'] = '('
        Stack top is '[' which does NOT match '(' -> return false
```

## Complexity Analysis

| Approach           | Time Complexity | Space Complexity | Notes                                      |
|--------------------|-----------------|------------------|--------------------------------------------|
| Stack              | O(n)            | O(n)             | Single pass; stack holds at most n/2 items |
| String Replacement | O(n^2)          | O(n)             | Each pass is O(n), up to n/2 passes needed |

## Key Takeaways

1. **Stacks naturally model nested structures.** Whenever you see matching pairs that must respect nesting order, think stack.
2. **Use a hash map for bracket matching.** Mapping closing brackets to opening brackets avoids messy if-else chains and makes the code extensible.
3. **Check both conditions for closing brackets:** the stack must not be empty AND the top must match. Missing the empty-stack check is a common bug.
4. **Edge cases to remember:** empty string (valid), single character (invalid), all openers with no closers (invalid), correct characters but wrong nesting order like `([)]` (invalid).
5. **This is one of the most frequently asked interview questions.** Master the stack-based solution until you can write it from memory.
