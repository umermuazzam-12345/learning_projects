# Lesson 19: Evaluate Reverse Polish Notation

## Problem Statement

Evaluate the value of an arithmetic expression in **Reverse Polish Notation** (postfix notation).

Valid operators are `+`, `-`, `*`, and `/`. Each operand may be an integer or another expression. Division between two integers should truncate toward zero.

It is guaranteed that the given RPN expression is always valid -- there are always enough operands for each operator.

### Examples

```
Input: tokens = ["2", "1", "+", "3", "*"]
Output: 9
Explanation: ((2 + 1) * 3) = 9

Input: tokens = ["4", "13", "5", "/", "+"]
Output: 6
Explanation: (4 + (13 / 5)) = (4 + 2) = 6

Input: tokens = ["10", "6", "9", "3", "+", "-11", "*", "/", "*", "17", "+", "5", "+"]
Output: 22
Explanation:
  ((10 * (6 / ((9 + 3) * -11))) + 17) + 5
= ((10 * (6 / (12 * -11))) + 17) + 5
= ((10 * (6 / -132)) + 17) + 5
= ((10 * 0) + 17) + 5
= (0 + 17) + 5
= 22
```

**Constraints:**
- `1 <= tokens.length <= 10^4`
- `tokens[i]` is either an operator (`+`, `-`, `*`, `/`) or an integer in the range `[-200, 200]`.

## Step-by-Step Approach

### Approach 1: Stack (Standard)

1. Create an empty stack.
2. Iterate through each token:
   - If the token is a number, push it onto the stack.
   - If the token is an operator (`+`, `-`, `*`, `/`):
     - Pop the top two elements. The first popped is the **right** operand, the second is the **left** operand.
     - Apply the operator: `left OP right`.
     - Push the result back onto the stack.
3. After processing all tokens, the single remaining element on the stack is the answer.

**Critical detail:** The order of operands matters for `-` and `/`. The second popped value is the left operand.

### Approach 2: Recursive Descent (Less Common)

1. Start from the last token.
2. If it is a number, return it.
3. If it is an operator, recursively evaluate the right operand (second-to-last), then the left operand.
4. Combine with the operator.

This approach processes the tokens in reverse and is less intuitive. The stack approach is strongly preferred for interviews.

## Solution in JavaScript

### Approach 1: Stack

```javascript
function evalRPN(tokens) {
  const stack = [];
  const operators = new Set(['+', '-', '*', '/']);

  for (const token of tokens) {
    if (operators.has(token)) {
      const right = stack.pop();
      const left = stack.pop();

      switch (token) {
        case '+': stack.push(left + right); break;
        case '-': stack.push(left - right); break;
        case '*': stack.push(left * right); break;
        case '/': stack.push(Math.trunc(left / right)); break;
      }
    } else {
      stack.push(Number(token));
    }
  }

  return stack[0];
}
```

### Approach 2: Recursive

```javascript
function evalRPNRecursive(tokens) {
  let index = tokens.length - 1;

  function evaluate() {
    const token = tokens[index--];
    if (!['+', '-', '*', '/'].includes(token)) {
      return Number(token);
    }
    const right = evaluate();
    const left = evaluate();

    switch (token) {
      case '+': return left + right;
      case '-': return left - right;
      case '*': return left * right;
      case '/': return Math.trunc(left / right);
    }
  }

  return evaluate();
}
```

## Solution in Python

### Approach 1: Stack

```python
def eval_rpn(tokens: list[str]) -> int:
    stack = []
    operators = {'+', '-', '*', '/'}

    for token in tokens:
        if token in operators:
            right = stack.pop()
            left = stack.pop()

            if token == '+':
                stack.append(left + right)
            elif token == '-':
                stack.append(left - right)
            elif token == '*':
                stack.append(left * right)
            elif token == '/':
                # int() truncates toward zero (Python's // floors toward -inf)
                stack.append(int(left / right))
        else:
            stack.append(int(token))

    return stack[0]
```

### Approach 2: Recursive

```python
def eval_rpn_recursive(tokens: list[str]) -> int:
    index = len(tokens) - 1

    def evaluate() -> int:
        nonlocal index
        token = tokens[index]
        index -= 1

        if token not in {'+', '-', '*', '/'}:
            return int(token)

        right = evaluate()
        left = evaluate()

        if token == '+':
            return left + right
        elif token == '-':
            return left - right
        elif token == '*':
            return left * right
        elif token == '/':
            return int(left / right)

    return evaluate()
```

## Walkthrough Example

**Input:** `tokens = ["4", "13", "5", "/", "+"]`

```
Step 1: token = "4"
        "4" is a number -> push 4
        Stack: [4]

Step 2: token = "13"
        "13" is a number -> push 13
        Stack: [4, 13]

Step 3: token = "5"
        "5" is a number -> push 5
        Stack: [4, 13, 5]

Step 4: token = "/"
        "/" is an operator
        Pop right = 5
        Pop left  = 13
        Compute: 13 / 5 = 2.6 -> truncate toward zero = 2
        Push 2
        Stack: [4, 2]

Step 5: token = "+"
        "+" is an operator
        Pop right = 2
        Pop left  = 4
        Compute: 4 + 2 = 6
        Push 6
        Stack: [6]

All tokens processed. Answer = 6
```

**Division truncation examples:**

```
 7 /  2 =  3.5 -> trunc ->  3
-7 /  2 = -3.5 -> trunc -> -3
 7 / -2 = -3.5 -> trunc -> -3
-7 / -2 =  3.5 -> trunc ->  3
```

**Python warning:** `//` in Python floors toward negative infinity (`-7 // 2 = -4`), which is NOT the same as truncation toward zero. Use `int(left / right)` instead.

## Complexity Analysis

| Approach   | Time Complexity | Space Complexity | Notes                                               |
|------------|-----------------|------------------|-----------------------------------------------------|
| Stack      | O(n)            | O(n)             | Single pass; stack holds at most (n+1)/2 operands   |
| Recursive  | O(n)            | O(n)             | Call stack depth up to n in worst case               |

## Key Takeaways

1. **RPN eliminates the need for parentheses and operator precedence rules.** The order of operations is encoded in the token sequence itself. This is why calculators and compilers use postfix notation internally.
2. **Operand order matters.** When popping two values for `-` or `/`, the first popped is the right operand and the second is the left. Getting this backwards is the number one bug.
3. **Truncation toward zero vs. floor division.** In Python, `//` floors toward negative infinity, so `-7 // 2 = -4`. Use `int(a / b)` to truncate toward zero and get `-3`. JavaScript's `Math.trunc()` handles this correctly.
4. **The stack approach is the standard interview answer.** It is clean, O(n), and easy to explain. Mention the recursive approach only if asked for alternatives.
5. **Validate your understanding of RPN by converting infix to postfix mentally.** For example, `(3 + 4) * 5` becomes `3 4 + 5 *`. This helps you verify your test cases.
