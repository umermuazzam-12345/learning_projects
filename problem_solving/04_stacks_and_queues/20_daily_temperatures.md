# Lesson 20: Daily Temperatures

## Problem Statement

Given an array of integers `temperatures` where `temperatures[i]` is the daily temperature on day `i`, return an array `answer` such that `answer[i]` is the number of days you have to wait after the `i`-th day to get a warmer temperature. If there is no future day with a warmer temperature, set `answer[i] = 0`.

### Examples

```
Input: temperatures = [73, 74, 75, 71, 69, 72, 76, 73]
Output:               [1,  1,  4,  2,  1,  1,  0,  0]

Input: temperatures = [30, 40, 50, 60]
Output:               [1,  1,  1,  0]

Input: temperatures = [30, 60, 90]
Output:               [1,  1,  0]

Input: temperatures = [90, 80, 70, 60]
Output:               [0,  0,  0,  0]
```

**Constraints:**
- `1 <= temperatures.length <= 10^5`
- `30 <= temperatures[i] <= 100`

## Step-by-Step Approach

### Approach 1: Monotonic Decreasing Stack (Optimal)

A **monotonic stack** maintains elements in a specific order (increasing or decreasing). Here we use a stack that stores indices and keeps the corresponding temperatures in decreasing order from bottom to top.

1. Initialize `answer` array of the same length, filled with 0.
2. Initialize an empty stack (it will store indices).
3. Iterate through the temperatures from left to right:
   - While the stack is not empty AND the current temperature is greater than the temperature at the index on top of the stack:
     - Pop the index from the stack.
     - Set `answer[popped_index] = current_index - popped_index`.
   - Push the current index onto the stack.
4. Any indices remaining in the stack have no warmer future day; their answer stays 0.

**Why this works:** The stack holds indices of days still waiting for a warmer day. When we encounter a warmer temperature, we resolve all waiting days that are colder than the current day.

### Approach 2: Brute Force

1. For each day `i`, scan forward through days `i+1, i+2, ...` until a warmer temperature is found.
2. Record the distance, or 0 if none found.

Simple but O(n^2) in the worst case.

### Approach 3: Backward Iteration with Optimization

1. Process temperatures from right to left.
2. For each day, use the `answer` array to skip ahead. If `temperatures[j]` is not warmer, jump by `answer[j]` days (since all days in between are also not warmer).
3. This can be faster in practice but is harder to reason about and still O(n^2) worst case in some formulations.

## Solution in JavaScript

### Approach 1: Monotonic Stack

```javascript
function dailyTemperatures(temperatures) {
  const n = temperatures.length;
  const answer = new Array(n).fill(0);
  const stack = []; // stores indices

  for (let i = 0; i < n; i++) {
    while (
      stack.length > 0 &&
      temperatures[i] > temperatures[stack[stack.length - 1]]
    ) {
      const prevIndex = stack.pop();
      answer[prevIndex] = i - prevIndex;
    }
    stack.push(i);
  }

  return answer;
}
```

### Approach 2: Brute Force

```javascript
function dailyTemperaturesBrute(temperatures) {
  const n = temperatures.length;
  const answer = new Array(n).fill(0);

  for (let i = 0; i < n; i++) {
    for (let j = i + 1; j < n; j++) {
      if (temperatures[j] > temperatures[i]) {
        answer[i] = j - i;
        break;
      }
    }
  }

  return answer;
}
```

## Solution in Python

### Approach 1: Monotonic Stack

```python
def daily_temperatures(temperatures: list[int]) -> list[int]:
    n = len(temperatures)
    answer = [0] * n
    stack = []  # stores indices

    for i in range(n):
        while stack and temperatures[i] > temperatures[stack[-1]]:
            prev_index = stack.pop()
            answer[prev_index] = i - prev_index
        stack.append(i)

    return answer
```

### Approach 2: Brute Force

```python
def daily_temperatures_brute(temperatures: list[int]) -> list[int]:
    n = len(temperatures)
    answer = [0] * n

    for i in range(n):
        for j in range(i + 1, n):
            if temperatures[j] > temperatures[i]:
                answer[i] = j - i
                break

    return answer
```

## Walkthrough Example

**Input:** `temperatures = [73, 74, 75, 71, 69, 72, 76, 73]`

Using Approach 1 (Monotonic Stack):

```
i=0, temp=73
  Stack is empty, push index 0
  Stack: [0]          answer: [0,0,0,0,0,0,0,0]

i=1, temp=74
  74 > temps[0]=73 -> pop 0, answer[0] = 1-0 = 1
  Stack empty, stop popping. Push index 1
  Stack: [1]          answer: [1,0,0,0,0,0,0,0]

i=2, temp=75
  75 > temps[1]=74 -> pop 1, answer[1] = 2-1 = 1
  Stack empty, stop popping. Push index 2
  Stack: [2]          answer: [1,1,0,0,0,0,0,0]

i=3, temp=71
  71 > temps[2]=75? No. Push index 3
  Stack: [2, 3]       answer: [1,1,0,0,0,0,0,0]

i=4, temp=69
  69 > temps[3]=71? No. Push index 4
  Stack: [2, 3, 4]    answer: [1,1,0,0,0,0,0,0]

i=5, temp=72
  72 > temps[4]=69? Yes -> pop 4, answer[4] = 5-4 = 1
  72 > temps[3]=71? Yes -> pop 3, answer[3] = 5-3 = 2
  72 > temps[2]=75? No. Push index 5
  Stack: [2, 5]       answer: [1,1,0,2,1,0,0,0]

i=6, temp=76
  76 > temps[5]=72? Yes -> pop 5, answer[5] = 6-5 = 1
  76 > temps[2]=75? Yes -> pop 2, answer[2] = 6-2 = 4
  Stack empty, stop popping. Push index 6
  Stack: [6]          answer: [1,1,4,2,1,1,0,0]

i=7, temp=73
  73 > temps[6]=76? No. Push index 7
  Stack: [6, 7]       answer: [1,1,4,2,1,1,0,0]

Done. Indices 6 and 7 remain in stack -> their answer stays 0.

Final answer: [1, 1, 4, 2, 1, 1, 0, 0]
```

**Visualization of the stack state (showing temperatures, not indices):**

```
Step   | Action                | Stack (temps at indices)
-------|-----------------------|------------------------
i=0    | push 73               | [73]
i=1    | pop 73, push 74       | [74]
i=2    | pop 74, push 75       | [75]
i=3    | push 71               | [75, 71]
i=4    | push 69               | [75, 71, 69]
i=5    | pop 69, pop 71, push 72 | [75, 72]
i=6    | pop 72, pop 75, push 76 | [76]
i=7    | push 73               | [76, 73]

The stack always maintains decreasing order -- this is the monotonic property.
```

## Complexity Analysis

| Approach         | Time Complexity | Space Complexity | Notes                                                    |
|------------------|-----------------|------------------|----------------------------------------------------------|
| Monotonic Stack  | O(n)            | O(n)             | Each index pushed and popped at most once                |
| Brute Force      | O(n^2)          | O(n)             | Nested loops; worst case is strictly decreasing temps    |

## Key Takeaways

1. **Monotonic stacks solve "next greater/smaller element" problems in O(n).** Whenever you need to find the next element that is greater (or smaller) than the current one, think monotonic stack.
2. **Store indices, not values.** The stack holds indices so you can compute distances. You can always look up the value via `temperatures[index]`.
3. **Each element is pushed and popped at most once.** This is why the time complexity is O(n) despite the while loop inside the for loop. Across all iterations, the total number of pops cannot exceed n.
4. **The monotonic property is the invariant.** After every iteration, the temperatures at the indices in the stack are in strictly decreasing order. This invariant is what makes the algorithm correct.
5. **Common problems using monotonic stacks:**
   - Next Greater Element (I, II, III)
   - Largest Rectangle in Histogram
   - Trapping Rain Water
   - Stock Span Problem
   - Sum of Subarray Minimums
