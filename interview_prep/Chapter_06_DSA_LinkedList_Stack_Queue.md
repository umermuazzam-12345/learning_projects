# Chapter 6: Linked Lists, Stacks, and Queues

---

## Part 1: Linked Lists

A linked list is a linear data structure where each element (node) contains a value and a pointer to the next node. Unlike arrays, linked lists do not store elements in contiguous memory, which gives them O(1) insertion/deletion at known positions but O(n) access by index.

---

### Types of Linked Lists

#### 1. Singly Linked List

Each node has a `val` and a `next` pointer. Traversal is one-directional.

```javascript
class ListNode {
  constructor(val = 0, next = null) {
    this.val = val;
    this.next = next;
  }
}

// Helper: create linked list from array
function createList(arr) {
  const dummy = new ListNode(0);
  let current = dummy;
  for (const val of arr) {
    current.next = new ListNode(val);
    current = current.next;
  }
  return dummy.next;
}

// Helper: convert linked list to array (for testing)
function toArray(head) {
  const result = [];
  while (head) {
    result.push(head.val);
    head = head.next;
  }
  return result;
}
```

#### 2. Doubly Linked List

Each node has `prev` and `next` pointers, allowing bidirectional traversal. Useful for LRU Cache and deque implementations.

```javascript
class DoublyListNode {
  constructor(val = 0, prev = null, next = null) {
    this.val = val;
    this.prev = prev;
    this.next = next;
  }
}
```

#### 3. Circular Linked List

The last node's `next` pointer points back to the head, forming a cycle. Used in round-robin scheduling and circular buffer implementations.

```javascript
// Detect if a list is circular
function isCircular(head) {
  if (!head) return false;
  let current = head.next;
  while (current && current !== head) {
    current = current.next;
  }
  return current === head;
}
```

---

### Key Technique: Fast/Slow Pointer (Floyd's Tortoise and Hare)

Two pointers traverse the list at different speeds. The slow pointer moves one step at a time, the fast pointer moves two steps.

**Applications:**
- **Cycle detection:** If there is a cycle, the fast pointer will eventually meet the slow pointer.
- **Finding the middle:** When the fast pointer reaches the end, the slow pointer is at the middle.
- **Finding cycle start:** After detection, reset one pointer to head and move both at the same speed -- they meet at the cycle start.

```javascript
// Find the middle node
function findMiddle(head) {
  let slow = head;
  let fast = head;
  while (fast && fast.next) {
    slow = slow.next;
    fast = fast.next.next;
  }
  return slow; // Middle node
}
```

**Common interview tip:** When problems mention linked lists, always consider whether a dummy head node can simplify edge cases (empty list, single node, operations at the head).

---

### Linked List Problems

---

#### Problem 1: Reverse Linked List

**Problem Statement:**
Given the head of a singly linked list, reverse the list and return the new head.

**Approach:**

*Iterative:* Use three pointers: `prev`, `current`, and `next`. At each step, reverse the `next` pointer of the current node.

*Recursive:* Recursively reverse the rest of the list, then point the next node back to the current node.

```javascript
// Iterative approach
function reverseList(head) {
  let prev = null;
  let current = head;

  while (current) {
    const next = current.next; // Save next node
    current.next = prev;       // Reverse the pointer
    prev = current;            // Move prev forward
    current = next;            // Move current forward
  }

  return prev; // prev is the new head
}

// Recursive approach
function reverseListRecursive(head) {
  // Base case: empty list or single node
  if (!head || !head.next) return head;

  // Reverse the rest of the list
  const newHead = reverseListRecursive(head.next);

  // Make the next node point back to current
  head.next.next = head;
  head.next = null;

  return newHead;
}

// Example:
// reverseList(createList([1,2,3,4,5]))
// => 5 -> 4 -> 3 -> 2 -> 1
```

**Time Complexity:** O(n)
**Space Complexity:** O(1) iterative, O(n) recursive (call stack).

---

#### Problem 2: Detect Cycle (Floyd's Algorithm)

**Problem Statement:**
Given the head of a linked list, determine if the list has a cycle. A cycle exists if some node can be reached again by continuously following the `next` pointer.

**Approach:**

*Brute Force (Hash Set):* Track visited nodes. If a node is visited twice, there is a cycle. O(n) time and space.

*Optimal (Floyd's Tortoise and Hare):* Use a slow pointer (1 step) and fast pointer (2 steps). If they meet, there is a cycle. If the fast pointer reaches null, there is no cycle.

```javascript
function hasCycle(head) {
  let slow = head;
  let fast = head;

  while (fast && fast.next) {
    slow = slow.next;
    fast = fast.next.next;

    if (slow === fast) return true;
  }

  return false;
}

// Follow-up: Find the node where the cycle begins
function detectCycle(head) {
  let slow = head;
  let fast = head;

  // Phase 1: Detect cycle
  while (fast && fast.next) {
    slow = slow.next;
    fast = fast.next.next;

    if (slow === fast) {
      // Phase 2: Find cycle start
      // Reset one pointer to head, move both at speed 1
      let entry = head;
      while (entry !== slow) {
        entry = entry.next;
        slow = slow.next;
      }
      return entry; // Cycle start node
    }
  }

  return null; // No cycle
}
```

**Time Complexity:** O(n)
**Space Complexity:** O(1)

**Why does Phase 2 work?** Let the distance from head to cycle start be `a`, cycle start to meeting point be `b`, and the rest of the cycle be `c`. When they meet: slow traveled `a + b`, fast traveled `a + b + c + b`. Since fast moves twice as fast: `2(a + b) = a + 2b + c`, so `a = c`. Thus, moving from head and from the meeting point at the same speed, they meet at the cycle start.

---

#### Problem 3: Merge Two Sorted Lists

**Problem Statement:**
Merge two sorted linked lists into one sorted list by splicing their nodes together. Return the head of the merged list.

**Approach:**

Use a dummy node as the start of the merged list. Compare the heads of both lists, append the smaller one, and advance that pointer. When one list is exhausted, append the remaining nodes of the other.

```javascript
function mergeTwoLists(list1, list2) {
  const dummy = new ListNode(0);
  let current = dummy;

  while (list1 && list2) {
    if (list1.val <= list2.val) {
      current.next = list1;
      list1 = list1.next;
    } else {
      current.next = list2;
      list2 = list2.next;
    }
    current = current.next;
  }

  // Append remaining nodes
  current.next = list1 || list2;

  return dummy.next;
}

// Example:
// mergeTwoLists(createList([1,2,4]), createList([1,3,4]))
// => 1 -> 1 -> 2 -> 3 -> 4 -> 4
```

**Time Complexity:** O(n + m)
**Space Complexity:** O(1)

---

#### Problem 4: Remove Nth Node From End of List

**Problem Statement:**
Given the head of a linked list, remove the nth node from the end and return the head.

**Approach:**

*Two-pass:* Count the length, then remove the (length - n)th node. O(n).

*One-pass (Two Pointers):* Move a `fast` pointer n steps ahead. Then move both `fast` and `slow` together. When `fast` reaches the end, `slow` is at the node just before the one to remove. Use a dummy node to handle edge cases.

```javascript
function removeNthFromEnd(head, n) {
  const dummy = new ListNode(0, head);
  let fast = dummy;
  let slow = dummy;

  // Move fast n+1 steps ahead
  for (let i = 0; i <= n; i++) {
    fast = fast.next;
  }

  // Move both until fast reaches the end
  while (fast) {
    fast = fast.next;
    slow = slow.next;
  }

  // slow.next is the node to remove
  slow.next = slow.next.next;

  return dummy.next;
}

// Example:
// removeNthFromEnd(createList([1,2,3,4,5]), 2)
// => 1 -> 2 -> 3 -> 5  (removed node 4)
```

**Time Complexity:** O(n) -- single pass.
**Space Complexity:** O(1)

---

#### Problem 5: Add Two Numbers

**Problem Statement:**
Two non-negative integers are represented as linked lists where each node contains a single digit. The digits are stored in reverse order. Add the two numbers and return the sum as a linked list.

**Approach:**

Traverse both lists simultaneously, adding corresponding digits along with any carry. Create new nodes for the result. Handle the case where lists have different lengths and a final carry.

```javascript
function addTwoNumbers(l1, l2) {
  const dummy = new ListNode(0);
  let current = dummy;
  let carry = 0;

  while (l1 || l2 || carry) {
    const val1 = l1 ? l1.val : 0;
    const val2 = l2 ? l2.val : 0;
    const sum = val1 + val2 + carry;

    carry = Math.floor(sum / 10);
    current.next = new ListNode(sum % 10);
    current = current.next;

    if (l1) l1 = l1.next;
    if (l2) l2 = l2.next;
  }

  return dummy.next;
}

// Example:
// addTwoNumbers(createList([2,4,3]), createList([5,6,4]))
// => 7 -> 0 -> 8  (342 + 465 = 807)
```

**Time Complexity:** O(max(n, m))
**Space Complexity:** O(max(n, m))

---

#### Problem 6: Intersection of Two Linked Lists

**Problem Statement:**
Given the heads of two singly linked lists, return the node at which they intersect. If they do not intersect, return `null`.

**Approach:**

*Brute Force:* For each node in list A, check if it exists in list B. O(n*m).

*Optimal (Two Pointers):* Pointer A traverses list A then list B. Pointer B traverses list B then list A. They will meet at the intersection node (or both reach null) because they travel the same total distance: `lenA + lenB`.

```javascript
function getIntersectionNode(headA, headB) {
  if (!headA || !headB) return null;

  let ptrA = headA;
  let ptrB = headB;

  // When a pointer reaches the end, redirect to the other list's head
  // They will meet at the intersection or at null
  while (ptrA !== ptrB) {
    ptrA = ptrA ? ptrA.next : headB;
    ptrB = ptrB ? ptrB.next : headA;
  }

  return ptrA;
}
```

**Time Complexity:** O(n + m)
**Space Complexity:** O(1)

**Why it works:** If list A has length `a + c` and list B has length `b + c` (where `c` is the shared suffix), then pointer A travels `a + c + b` and pointer B travels `b + c + a` before meeting at the intersection.

---

#### Problem 7: Palindrome Linked List

**Problem Statement:**
Given the head of a singly linked list, return `true` if it is a palindrome.

**Approach:**

*Brute Force:* Copy values to an array and check if the array is a palindrome. O(n) time, O(n) space.

*Optimal:* (1) Find the middle using fast/slow pointers. (2) Reverse the second half. (3) Compare both halves. (4) Optionally restore the list.

```javascript
function isPalindrome(head) {
  if (!head || !head.next) return true;

  // Step 1: Find the middle
  let slow = head;
  let fast = head;
  while (fast.next && fast.next.next) {
    slow = slow.next;
    fast = fast.next.next;
  }

  // Step 2: Reverse the second half
  let secondHalf = reverseList(slow.next);

  // Step 3: Compare both halves
  let firstHalf = head;
  let temp = secondHalf; // Save for restoration
  let isPalin = true;

  while (secondHalf) {
    if (firstHalf.val !== secondHalf.val) {
      isPalin = false;
      break;
    }
    firstHalf = firstHalf.next;
    secondHalf = secondHalf.next;
  }

  // Step 4: Restore the list (optional but good practice)
  slow.next = reverseList(temp);

  return isPalin;
}

function reverseList(head) {
  let prev = null;
  let current = head;
  while (current) {
    const next = current.next;
    current.next = prev;
    prev = current;
    current = next;
  }
  return prev;
}

// Example:
// isPalindrome(createList([1,2,2,1])) => true
// isPalindrome(createList([1,2])) => false
```

**Time Complexity:** O(n)
**Space Complexity:** O(1)

---

#### Problem 8: Reorder List

**Problem Statement:**
Given the head of a singly linked list `L0 -> L1 -> ... -> Ln-1 -> Ln`, reorder it to `L0 -> Ln -> L1 -> Ln-1 -> L2 -> Ln-2 -> ...`. You must not modify the values, only the nodes themselves.

**Approach:**

Three steps:
1. Find the middle using fast/slow pointers.
2. Reverse the second half.
3. Merge the two halves by alternating nodes.

```javascript
function reorderList(head) {
  if (!head || !head.next) return;

  // Step 1: Find middle
  let slow = head;
  let fast = head;
  while (fast.next && fast.next.next) {
    slow = slow.next;
    fast = fast.next.next;
  }

  // Step 2: Reverse second half
  let second = reverseList(slow.next);
  slow.next = null; // Cut the list in half

  // Step 3: Merge alternately
  let first = head;
  while (second) {
    const temp1 = first.next;
    const temp2 = second.next;
    first.next = second;
    second.next = temp1;
    first = temp1;
    second = temp2;
  }
}

function reverseList(head) {
  let prev = null;
  let current = head;
  while (current) {
    const next = current.next;
    current.next = prev;
    prev = current;
    current = next;
  }
  return prev;
}

// Example:
// Input:  1 -> 2 -> 3 -> 4 -> 5
// Output: 1 -> 5 -> 2 -> 4 -> 3
```

**Time Complexity:** O(n)
**Space Complexity:** O(1)

---

#### Problem 9: Copy List with Random Pointer

**Problem Statement:**
A linked list has nodes with a `next` pointer and a `random` pointer that can point to any node in the list or `null`. Construct a deep copy of the list.

**Approach:**

*Hash Map:* Create a map from original nodes to their copies. Two passes: first create all copy nodes, then set `next` and `random` pointers.

*Interleaving (O(1) space):* Insert copy nodes between original nodes, set random pointers, then separate the two lists.

```javascript
// Hash Map approach
function copyRandomList(head) {
  if (!head) return null;

  const map = new Map();

  // First pass: create all copy nodes
  let current = head;
  while (current) {
    map.set(current, new Node(current.val));
    current = current.next;
  }

  // Second pass: set next and random pointers
  current = head;
  while (current) {
    const copy = map.get(current);
    copy.next = map.get(current.next) || null;
    copy.random = map.get(current.random) || null;
    current = current.next;
  }

  return map.get(head);
}

// Interleaving approach (O(1) extra space)
function copyRandomListOptimal(head) {
  if (!head) return null;

  // Step 1: Insert copy nodes after originals
  // A -> A' -> B -> B' -> C -> C'
  let current = head;
  while (current) {
    const copy = new Node(current.val);
    copy.next = current.next;
    current.next = copy;
    current = copy.next;
  }

  // Step 2: Set random pointers for copy nodes
  current = head;
  while (current) {
    if (current.random) {
      current.next.random = current.random.next;
    }
    current = current.next.next;
  }

  // Step 3: Separate the two lists
  const newHead = head.next;
  current = head;
  while (current) {
    const copy = current.next;
    current.next = copy.next;
    copy.next = copy.next ? copy.next.next : null;
    current = current.next;
  }

  return newHead;
}
```

**Time Complexity:** O(n)
**Space Complexity:** O(n) for hash map, O(1) for interleaving.

---

#### Problem 10: LRU Cache

**Problem Statement:**
Design a data structure that follows the constraints of a Least Recently Used (LRU) cache. Implement `LRUCache` with:
- `LRUCache(capacity)` -- initialize with positive capacity.
- `get(key)` -- return the value if key exists (and mark as recently used), otherwise -1.
- `put(key, value)` -- update or insert. If capacity is exceeded, evict the least recently used key.

Both operations must run in O(1) time.

**Approach:**

Combine a hash map (for O(1) key lookup) with a doubly linked list (for O(1) removal/insertion to track usage order). The most recently used item is at the head; the least recently used is at the tail.

```javascript
class LRUNode {
  constructor(key, val) {
    this.key = key;
    this.val = val;
    this.prev = null;
    this.next = null;
  }
}

class LRUCache {
  constructor(capacity) {
    this.capacity = capacity;
    this.map = new Map();

    // Dummy head and tail to simplify edge cases
    this.head = new LRUNode(0, 0);
    this.tail = new LRUNode(0, 0);
    this.head.next = this.tail;
    this.tail.prev = this.head;
  }

  // Remove a node from the doubly linked list
  _remove(node) {
    node.prev.next = node.next;
    node.next.prev = node.prev;
  }

  // Insert a node right after the head (most recently used position)
  _insertAfterHead(node) {
    node.next = this.head.next;
    node.prev = this.head;
    this.head.next.prev = node;
    this.head.next = node;
  }

  get(key) {
    if (!this.map.has(key)) return -1;

    const node = this.map.get(key);
    // Move to front (most recently used)
    this._remove(node);
    this._insertAfterHead(node);
    return node.val;
  }

  put(key, value) {
    if (this.map.has(key)) {
      // Update existing node
      const node = this.map.get(key);
      node.val = value;
      this._remove(node);
      this._insertAfterHead(node);
    } else {
      // Insert new node
      const node = new LRUNode(key, value);
      this.map.set(key, node);
      this._insertAfterHead(node);

      // Evict if over capacity
      if (this.map.size > this.capacity) {
        const lru = this.tail.prev; // Least recently used
        this._remove(lru);
        this.map.delete(lru.key);
      }
    }
  }
}

// Example:
// const cache = new LRUCache(2);
// cache.put(1, 1);       // cache: {1=1}
// cache.put(2, 2);       // cache: {1=1, 2=2}
// cache.get(1);          // returns 1, cache: {2=2, 1=1}
// cache.put(3, 3);       // evicts key 2, cache: {1=1, 3=3}
// cache.get(2);          // returns -1 (not found)
// cache.put(4, 4);       // evicts key 1, cache: {3=3, 4=4}
// cache.get(1);          // returns -1
// cache.get(3);          // returns 3
// cache.get(4);          // returns 4
```

**Time Complexity:** O(1) for both `get` and `put`.
**Space Complexity:** O(capacity).

---

#### Problem 11: Flatten a Multilevel Doubly Linked List

**Problem Statement:**
A doubly linked list has nodes that may also have a `child` pointer to a separate doubly linked list. Flatten the list so that all nodes appear in a single-level doubly linked list. The child list should be inserted between the current node and its next node.

**Approach:**

*Iterative:* When encountering a node with a child, find the tail of the child list. Connect the current node to the child, and the child's tail to the current node's next. Set child to null. Continue traversal.

```javascript
function flatten(head) {
  if (!head) return head;

  let current = head;

  while (current) {
    if (current.child) {
      const child = current.child;
      const next = current.next;

      // Find the tail of the child list
      let childTail = child;
      while (childTail.next) {
        childTail = childTail.next;
      }

      // Connect current to child
      current.next = child;
      child.prev = current;

      // Connect child tail to next
      childTail.next = next;
      if (next) {
        next.prev = childTail;
      }

      // Remove child pointer
      current.child = null;
    }

    current = current.next;
  }

  return head;
}

// Example:
// Input:  1 <-> 2 <-> 3 <-> 4 <-> 5
//                |
//                6 <-> 7 <-> 8
//                      |
//                      9 <-> 10
//
// Output: 1 <-> 2 <-> 6 <-> 7 <-> 9 <-> 10 <-> 8 <-> 3 <-> 4 <-> 5
```

**Time Complexity:** O(n) -- each node is visited at most twice.
**Space Complexity:** O(1)

---

#### Problem 12: Sort List (Merge Sort)

**Problem Statement:**
Given the head of a linked list, sort it in ascending order in O(n log n) time and O(1) space (ignoring recursion stack).

**Approach:**

Use merge sort on the linked list:
1. Find the middle using fast/slow pointers.
2. Recursively sort both halves.
3. Merge the two sorted halves.

Merge sort is ideal for linked lists because it does not require random access and merging is O(1) extra space.

```javascript
function sortList(head) {
  // Base case: empty or single node
  if (!head || !head.next) return head;

  // Step 1: Find the middle and split
  let slow = head;
  let fast = head.next; // Start fast one ahead so slow lands before middle
  while (fast && fast.next) {
    slow = slow.next;
    fast = fast.next.next;
  }

  const mid = slow.next;
  slow.next = null; // Split the list

  // Step 2: Recursively sort both halves
  const left = sortList(head);
  const right = sortList(mid);

  // Step 3: Merge sorted halves
  return mergeTwoLists(left, right);
}

function mergeTwoLists(l1, l2) {
  const dummy = new ListNode(0);
  let current = dummy;

  while (l1 && l2) {
    if (l1.val <= l2.val) {
      current.next = l1;
      l1 = l1.next;
    } else {
      current.next = l2;
      l2 = l2.next;
    }
    current = current.next;
  }

  current.next = l1 || l2;
  return dummy.next;
}

// Example:
// sortList(createList([4, 2, 1, 3]))
// => 1 -> 2 -> 3 -> 4
```

**Time Complexity:** O(n log n)
**Space Complexity:** O(log n) for recursion stack. Can be made O(1) with bottom-up merge sort.

---

## Part 2: Stacks

A stack is a Last-In-First-Out (LIFO) data structure. In JavaScript, arrays serve as stacks with `push()` and `pop()`.

**Core operations (all O(1)):**
- `push(item)` -- add to top
- `pop()` -- remove from top
- `peek()` / `top()` -- view top without removing
- `isEmpty()` -- check if empty

---

### Key Technique: Monotonic Stack

A monotonic stack maintains elements in either increasing or decreasing order. It is used to efficiently find the next greater/smaller element for every element in an array.

**Monotonic Decreasing Stack** (for "next greater element"):
```javascript
// For each element, find the next greater element
function nextGreaterElements(nums) {
  const result = new Array(nums.length).fill(-1);
  const stack = []; // Stack of indices

  for (let i = 0; i < nums.length; i++) {
    // Pop elements smaller than current -- current is their "next greater"
    while (stack.length > 0 && nums[stack[stack.length - 1]] < nums[i]) {
      result[stack.pop()] = nums[i];
    }
    stack.push(i);
  }

  return result;
}
```

---

### Stack Problems

---

#### Problem 1: Valid Parentheses

**Problem Statement:**
Given a string `s` containing `(`, `)`, `{`, `}`, `[`, and `]`, determine if the input string is valid (every open bracket is closed by the same type in the correct order).

**Approach:**

Push opening brackets onto the stack. For closing brackets, check that the stack's top has the matching opener.

```javascript
function isValid(s) {
  const stack = [];
  const pairs = { ")": "(", "}": "{", "]": "[" };

  for (const char of s) {
    if (char in pairs) {
      // Closing bracket
      if (stack.length === 0 || stack.pop() !== pairs[char]) {
        return false;
      }
    } else {
      // Opening bracket
      stack.push(char);
    }
  }

  return stack.length === 0;
}

// Example:
// isValid("()[]{}") => true
// isValid("(]") => false
// isValid("([)]") => false
// isValid("{[]}") => true
```

**Time Complexity:** O(n)
**Space Complexity:** O(n)

---

#### Problem 2: Min Stack

**Problem Statement:**
Design a stack that supports push, pop, top, and retrieving the minimum element, all in O(1) time.

**Approach:**

Use two stacks: one for the actual values and one to track the minimum at each level. Alternatively, use a single stack where each entry stores both the value and the current minimum.

```javascript
class MinStack {
  constructor() {
    this.stack = [];    // Stores [value, currentMin] pairs
  }

  push(val) {
    const currentMin =
      this.stack.length === 0
        ? val
        : Math.min(val, this.getMin());
    this.stack.push([val, currentMin]);
  }

  pop() {
    this.stack.pop();
  }

  top() {
    return this.stack[this.stack.length - 1][0];
  }

  getMin() {
    return this.stack[this.stack.length - 1][1];
  }
}

// Example:
// const minStack = new MinStack();
// minStack.push(-2);
// minStack.push(0);
// minStack.push(-3);
// minStack.getMin(); // => -3
// minStack.pop();
// minStack.top();    // => 0
// minStack.getMin(); // => -2
```

**Time Complexity:** O(1) for all operations.
**Space Complexity:** O(n)

---

#### Problem 3: Evaluate Reverse Polish Notation

**Problem Statement:**
Evaluate an arithmetic expression in Reverse Polish Notation (postfix notation). Valid operators are `+`, `-`, `*`, `/`. Each operand is an integer. Division truncates toward zero.

**Approach:**

Use a stack. For numbers, push them. For operators, pop two operands, apply the operator, and push the result.

```javascript
function evalRPN(tokens) {
  const stack = [];
  const operators = new Set(["+", "-", "*", "/"]);

  for (const token of tokens) {
    if (operators.has(token)) {
      const b = stack.pop(); // Second operand (popped first)
      const a = stack.pop(); // First operand

      let result;
      switch (token) {
        case "+": result = a + b; break;
        case "-": result = a - b; break;
        case "*": result = a * b; break;
        case "/": result = Math.trunc(a / b); break; // Truncate toward zero
      }
      stack.push(result);
    } else {
      stack.push(parseInt(token));
    }
  }

  return stack[0];
}

// Example:
// evalRPN(["2","1","+","3","*"]) => 9
// Explanation: ((2 + 1) * 3) = 9
//
// evalRPN(["4","13","5","/","+"]) => 6
// Explanation: (4 + (13 / 5)) = 4 + 2 = 6
```

**Time Complexity:** O(n)
**Space Complexity:** O(n)

---

#### Problem 4: Daily Temperatures

**Problem Statement:**
Given an array of daily temperatures, return an array where `answer[i]` is the number of days you have to wait after day `i` to get a warmer temperature. If there is no future warmer day, `answer[i] = 0`.

**Approach:**

*Brute Force:* For each day, scan forward. O(n^2).

*Optimal (Monotonic Decreasing Stack):* Use a stack of indices. For each temperature, pop all indices from the stack whose temperatures are lower than the current temperature (they found their answer). Push the current index.

```javascript
function dailyTemperatures(temperatures) {
  const n = temperatures.length;
  const answer = new Array(n).fill(0);
  const stack = []; // Stack of indices with decreasing temperatures

  for (let i = 0; i < n; i++) {
    // Pop all days that are colder than today
    while (
      stack.length > 0 &&
      temperatures[stack[stack.length - 1]] < temperatures[i]
    ) {
      const prevDay = stack.pop();
      answer[prevDay] = i - prevDay;
    }
    stack.push(i);
  }

  return answer;
}

// Example:
// dailyTemperatures([73,74,75,71,69,72,76,73])
// => [1, 1, 4, 2, 1, 1, 0, 0]
```

**Time Complexity:** O(n) -- each index is pushed and popped at most once.
**Space Complexity:** O(n)

---

#### Problem 5: Next Greater Element

**Problem Statement:**
Given two arrays `nums1` and `nums2` where `nums1` is a subset of `nums2`, find the next greater element in `nums2` for each element in `nums1`. The next greater element of `x` in `nums2` is the first element to the right of `x` that is greater than `x`. Return -1 if it does not exist.

**Approach:**

Use a monotonic stack to precompute the next greater element for every element in `nums2`, storing results in a hash map. Then look up each element of `nums1`.

```javascript
function nextGreaterElement(nums1, nums2) {
  const map = new Map(); // Maps value -> its next greater element
  const stack = [];

  // Process nums2 to find next greater for each element
  for (const num of nums2) {
    while (stack.length > 0 && stack[stack.length - 1] < num) {
      map.set(stack.pop(), num);
    }
    stack.push(num);
  }

  // Remaining elements in stack have no next greater
  // (they default to -1 via the map.get fallback)

  return nums1.map((num) => map.get(num) ?? -1);
}

// Example:
// nextGreaterElement([4, 1, 2], [1, 3, 4, 2])
// => [-1, 3, -1]
// 4 has no next greater in nums2
// 1's next greater in nums2 is 3
// 2 has no next greater in nums2
```

**Time Complexity:** O(n + m) where n = |nums1|, m = |nums2|.
**Space Complexity:** O(m)

---

#### Problem 6: Largest Rectangle in Histogram

**Problem Statement:**
Given an array of integers `heights` representing the histogram's bar heights (width of each bar is 1), find the area of the largest rectangle in the histogram.

**Approach:**

*Brute Force:* For each bar, expand left and right to find the largest rectangle with that bar as the shortest. O(n^2).

*Optimal (Monotonic Stack):* Maintain a stack of indices in increasing order of heights. When a bar is shorter than the stack's top, pop and calculate the area using the popped bar as the height. The width extends from the current position back to the new stack top.

```javascript
function largestRectangleArea(heights) {
  const stack = []; // Stack of indices with increasing heights
  let maxArea = 0;
  const n = heights.length;

  for (let i = 0; i <= n; i++) {
    // Use 0 as a sentinel for the last iteration to flush the stack
    const currentHeight = i === n ? 0 : heights[i];

    while (stack.length > 0 && heights[stack[stack.length - 1]] > currentHeight) {
      const height = heights[stack.pop()];
      // Width: from current index to the new top of stack
      const width = stack.length === 0 ? i : i - stack[stack.length - 1] - 1;
      maxArea = Math.max(maxArea, height * width);
    }

    stack.push(i);
  }

  return maxArea;
}

// Example:
// largestRectangleArea([2, 1, 5, 6, 2, 3]) => 10
// The rectangle with height 5 and width 2 (bars at index 2 and 3)
```

**Time Complexity:** O(n) -- each bar is pushed and popped at most once.
**Space Complexity:** O(n)

---

#### Problem 7: Implement Queue Using Stacks

**Problem Statement:**
Implement a first-in-first-out (FIFO) queue using only two stacks. The queue must support push, pop, peek, and empty.

**Approach:**

Use two stacks: `inStack` for pushes and `outStack` for pops. When `outStack` is empty and a pop/peek is needed, transfer all elements from `inStack` to `outStack` (reversing the order). This gives amortized O(1) per operation.

```javascript
class MyQueue {
  constructor() {
    this.inStack = [];  // For push operations
    this.outStack = []; // For pop/peek operations
  }

  push(x) {
    this.inStack.push(x);
  }

  pop() {
    this._transfer();
    return this.outStack.pop();
  }

  peek() {
    this._transfer();
    return this.outStack[this.outStack.length - 1];
  }

  empty() {
    return this.inStack.length === 0 && this.outStack.length === 0;
  }

  // Transfer from inStack to outStack only when outStack is empty
  _transfer() {
    if (this.outStack.length === 0) {
      while (this.inStack.length > 0) {
        this.outStack.push(this.inStack.pop());
      }
    }
  }
}

// Example:
// const q = new MyQueue();
// q.push(1);    // queue: [1]
// q.push(2);    // queue: [1, 2]
// q.peek();     // returns 1
// q.pop();      // returns 1, queue: [2]
// q.empty();    // returns false
```

**Time Complexity:** Amortized O(1) per operation. Each element is moved between stacks at most once.
**Space Complexity:** O(n)

---

#### Problem 8: Decode String

**Problem Statement:**
Given an encoded string like `"3[a2[c]]"`, return the decoded string `"accaccacc"`. The encoding rule is `k[encoded_string]`, where the encoded_string inside the brackets is repeated k times.

**Approach:**

Use a stack. When encountering `[`, push the current string and repeat count onto the stack. When encountering `]`, pop the count and previous string, and build `previousString + currentString.repeat(count)`.

```javascript
function decodeString(s) {
  const countStack = [];
  const stringStack = [];
  let currentStr = "";
  let currentNum = 0;

  for (const char of s) {
    if (char >= "0" && char <= "9") {
      // Build multi-digit number
      currentNum = currentNum * 10 + parseInt(char);
    } else if (char === "[") {
      // Save current state and start fresh
      countStack.push(currentNum);
      stringStack.push(currentStr);
      currentNum = 0;
      currentStr = "";
    } else if (char === "]") {
      // Pop and build the repeated string
      const count = countStack.pop();
      const prevStr = stringStack.pop();
      currentStr = prevStr + currentStr.repeat(count);
    } else {
      // Regular character
      currentStr += char;
    }
  }

  return currentStr;
}

// Example:
// decodeString("3[a]2[bc]") => "aaabcbc"
// decodeString("3[a2[c]]") => "accaccacc"
// decodeString("2[abc]3[cd]ef") => "abcabccdcdcdef"
```

**Time Complexity:** O(n * maxK) where n is the length of the output string.
**Space Complexity:** O(n) for the stack.

---

## Part 3: Queues

A queue is a First-In-First-Out (FIFO) data structure. In JavaScript, arrays can serve as queues using `push()` and `shift()`, though `shift()` is O(n). For performance-critical code, use a linked list or a library.

**Core operations:**
- `enqueue(item)` -- add to back
- `dequeue()` -- remove from front
- `peek()` / `front()` -- view front without removing
- `isEmpty()` -- check if empty

---

### Key Concepts

#### 1. BFS (Breadth-First Search) with Queues

Queues are the backbone of BFS. BFS explores all neighbors at the current depth before moving to the next depth level.

```javascript
// BFS template for graphs/trees
function bfs(root) {
  if (!root) return;

  const queue = [root];
  const visited = new Set();
  visited.add(root);

  while (queue.length > 0) {
    const node = queue.shift();

    // Process node

    for (const neighbor of node.neighbors) {
      if (!visited.has(neighbor)) {
        visited.add(neighbor);
        queue.push(neighbor);
      }
    }
  }
}

// BFS level-by-level (useful for "level order traversal")
function bfsLevelOrder(root) {
  if (!root) return [];

  const result = [];
  const queue = [root];

  while (queue.length > 0) {
    const levelSize = queue.length;
    const currentLevel = [];

    for (let i = 0; i < levelSize; i++) {
      const node = queue.shift();
      currentLevel.push(node.val);

      if (node.left) queue.push(node.left);
      if (node.right) queue.push(node.right);
    }

    result.push(currentLevel);
  }

  return result;
}
```

#### 2. Priority Queue / Heap Basics

A priority queue always dequeues the element with the highest (or lowest) priority. It is commonly implemented as a binary heap.

**Binary Heap Properties:**
- **Min-Heap:** Parent is always smaller than children. The root is the minimum.
- **Max-Heap:** Parent is always larger than children. The root is the maximum.
- **Shape:** A complete binary tree stored in an array.
  - Parent of index `i`: `Math.floor((i - 1) / 2)`
  - Left child of index `i`: `2 * i + 1`
  - Right child of index `i`: `2 * i + 2`

**Core operations:**
- `insert`: Add to the end, then "bubble up" (swap with parent until heap property is satisfied). O(log n).
- `extractMin/Max`: Remove the root, replace with the last element, then "bubble down". O(log n).
- `peek`: Return the root. O(1).

```javascript
class MinHeap {
  constructor() {
    this.heap = [];
  }

  size() {
    return this.heap.length;
  }

  peek() {
    return this.heap[0];
  }

  insert(val) {
    this.heap.push(val);
    this._bubbleUp(this.heap.length - 1);
  }

  extractMin() {
    if (this.heap.length === 0) return undefined;
    const min = this.heap[0];
    const last = this.heap.pop();
    if (this.heap.length > 0) {
      this.heap[0] = last;
      this._bubbleDown(0);
    }
    return min;
  }

  _bubbleUp(i) {
    while (i > 0) {
      const parent = Math.floor((i - 1) / 2);
      if (this.heap[parent] <= this.heap[i]) break;
      [this.heap[parent], this.heap[i]] = [this.heap[i], this.heap[parent]];
      i = parent;
    }
  }

  _bubbleDown(i) {
    const n = this.heap.length;
    while (true) {
      let smallest = i;
      const left = 2 * i + 1;
      const right = 2 * i + 2;

      if (left < n && this.heap[left] < this.heap[smallest]) {
        smallest = left;
      }
      if (right < n && this.heap[right] < this.heap[smallest]) {
        smallest = right;
      }

      if (smallest === i) break;
      [this.heap[smallest], this.heap[i]] = [this.heap[i], this.heap[smallest]];
      i = smallest;
    }
  }
}
```

---

### Queue Problems

---

#### Problem 1: Binary Tree Level Order Traversal

**Problem Statement:**
Given the root of a binary tree, return its level order traversal (values grouped by level from left to right).

**Approach:**

Use BFS with a queue. Process all nodes at the current level before moving to the next. Track the level size at the start of each iteration.

```javascript
function levelOrder(root) {
  if (!root) return [];

  const result = [];
  const queue = [root];

  while (queue.length > 0) {
    const levelSize = queue.length;
    const currentLevel = [];

    for (let i = 0; i < levelSize; i++) {
      const node = queue.shift();
      currentLevel.push(node.val);

      if (node.left) queue.push(node.left);
      if (node.right) queue.push(node.right);
    }

    result.push(currentLevel);
  }

  return result;
}

// Example (tree: 3 -> [9, 20 -> [15, 7]]):
// levelOrder(root) => [[3], [9, 20], [15, 7]]
```

**Time Complexity:** O(n)
**Space Complexity:** O(n) -- queue holds at most one level (up to n/2 for the widest level).

---

#### Problem 2: Rotting Oranges

**Problem Statement:**
In a grid, `0` is an empty cell, `1` is a fresh orange, `2` is a rotten orange. Every minute, fresh oranges adjacent (4-directionally) to a rotten orange become rotten. Return the minimum number of minutes until no fresh orange remains. Return -1 if impossible.

**Approach:**

Multi-source BFS: Start with all rotten oranges in the queue. Process level by level (each level = 1 minute). After BFS, check if any fresh oranges remain.

```javascript
function orangesRotting(grid) {
  const rows = grid.length;
  const cols = grid[0].length;
  const queue = [];
  let freshCount = 0;

  // Initialize: find all rotten oranges and count fresh ones
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      if (grid[r][c] === 2) {
        queue.push([r, c]);
      } else if (grid[r][c] === 1) {
        freshCount++;
      }
    }
  }

  if (freshCount === 0) return 0;

  const directions = [[0, 1], [0, -1], [1, 0], [-1, 0]];
  let minutes = 0;

  while (queue.length > 0) {
    const size = queue.length;

    for (let i = 0; i < size; i++) {
      const [r, c] = queue.shift();

      for (const [dr, dc] of directions) {
        const nr = r + dr;
        const nc = c + dc;

        if (
          nr >= 0 && nr < rows &&
          nc >= 0 && nc < cols &&
          grid[nr][nc] === 1
        ) {
          grid[nr][nc] = 2;
          freshCount--;
          queue.push([nr, nc]);
        }
      }
    }

    minutes++;
  }

  // Subtract 1 because the last increment happens after the last oranges rot
  // but no new oranges are added
  return freshCount === 0 ? minutes - 1 : -1;
}

// Example:
// orangesRotting([[2,1,1],[1,1,0],[0,1,1]]) => 4
// orangesRotting([[2,1,1],[0,1,1],[1,0,1]]) => -1 (bottom-left can't be reached)
```

**Time Complexity:** O(m * n)
**Space Complexity:** O(m * n)

---

#### Problem 3: Implement Stack Using Queues

**Problem Statement:**
Implement a LIFO stack using only two queues.

**Approach:**

On each push, add the new element to the queue, then rotate all previous elements behind it. This makes the most recent element always at the front. Pop and peek become O(1).

```javascript
class MyStack {
  constructor() {
    this.queue = [];
  }

  push(x) {
    this.queue.push(x);
    // Rotate all elements except the new one to the back
    for (let i = 0; i < this.queue.length - 1; i++) {
      this.queue.push(this.queue.shift());
    }
  }

  pop() {
    return this.queue.shift();
  }

  top() {
    return this.queue[0];
  }

  empty() {
    return this.queue.length === 0;
  }
}

// Example:
// const stack = new MyStack();
// stack.push(1);
// stack.push(2);
// stack.top();    // returns 2
// stack.pop();    // returns 2
// stack.empty();  // returns false
```

**Time Complexity:** O(n) for push, O(1) for pop, peek, empty.
**Space Complexity:** O(n)

---

#### Problem 4: Sliding Window Maximum

**Problem Statement:**
Given an array `nums` and a window size `k`, return the maximum value in each sliding window of size `k` as the window moves from left to right.

**Approach:**

*Brute Force:* For each window, find the max. O(n*k).

*Optimal (Monotonic Deque):* Use a double-ended queue (deque) that stores indices in decreasing order of their values. For each new element: (1) remove indices outside the window, (2) remove indices whose values are smaller than the current element (they can never be the max), (3) add the current index. The front of the deque is always the window's max.

```javascript
function maxSlidingWindow(nums, k) {
  const result = [];
  const deque = []; // Stores indices; values are in decreasing order

  for (let i = 0; i < nums.length; i++) {
    // Remove indices that are out of the current window
    while (deque.length > 0 && deque[0] < i - k + 1) {
      deque.shift();
    }

    // Remove indices whose values are smaller than the current element
    while (deque.length > 0 && nums[deque[deque.length - 1]] < nums[i]) {
      deque.pop();
    }

    deque.push(i);

    // Add the max of the current window (front of deque) once window is full
    if (i >= k - 1) {
      result.push(nums[deque[0]]);
    }
  }

  return result;
}

// Example:
// maxSlidingWindow([1,3,-1,-3,5,3,6,7], 3) => [3,3,5,5,6,7]
// Window positions and maxima:
// [1  3  -1] -3  5  3  6  7  => max = 3
//  1 [3  -1  -3] 5  3  6  7  => max = 3
//  1  3 [-1  -3  5] 3  6  7  => max = 5
//  1  3  -1 [-3  5  3] 6  7  => max = 5
//  1  3  -1  -3 [5  3  6] 7  => max = 6
//  1  3  -1  -3  5 [3  6  7] => max = 7
```

**Time Complexity:** O(n) -- each element is added and removed from the deque at most once.
**Space Complexity:** O(k) for the deque.

---

#### Problem 5: Kth Largest Element in a Stream

**Problem Statement:**
Design a class that finds the kth largest element in a stream. Implement `KthLargest(k, nums)` and `add(val)` which returns the kth largest element after adding `val`.

**Approach:**

Use a min-heap of size k. The root of the heap is the kth largest element. When adding a new value, if it is larger than the root, replace the root and re-heapify.

```javascript
class KthLargest {
  constructor(k, nums) {
    this.k = k;
    this.heap = new MinHeap();

    for (const num of nums) {
      this.add(num);
    }
  }

  add(val) {
    if (this.heap.size() < this.k) {
      this.heap.insert(val);
    } else if (val > this.heap.peek()) {
      this.heap.extractMin();
      this.heap.insert(val);
    }

    return this.heap.peek();
  }
}

// Uses the MinHeap class defined in the Priority Queue section above.

// Example:
// const kl = new KthLargest(3, [4, 5, 8, 2]);
// kl.add(3);  // returns 4 (heap: [4, 5, 8])
// kl.add(5);  // returns 5 (heap: [5, 5, 8])
// kl.add(10); // returns 5 (heap: [5, 8, 10])
// kl.add(9);  // returns 8 (heap: [8, 9, 10])
// kl.add(4);  // returns 8 (heap: [8, 9, 10])
```

**Time Complexity:** O(log k) per add, O(n log k) for initialization.
**Space Complexity:** O(k)

---

#### Problem 6: Task Scheduler

**Problem Statement:**
Given a list of tasks represented by characters and a cooldown interval `n`, find the minimum number of intervals (time units) needed to execute all tasks such that the same task has at least `n` intervals between executions. The CPU can be idle.

**Approach:**

*Greedy + Priority Queue:* Count task frequencies. In each round, execute the n+1 most frequent tasks (use a max-heap). If fewer tasks are available, the CPU idles. Continue until all tasks are done.

*Math Approach:* The minimum time is determined by the most frequent task. `time = (maxFreq - 1) * (n + 1) + countOfMaxFreqTasks`. The answer is the maximum of this and the total number of tasks.

```javascript
// Math approach (simpler and efficient)
function leastInterval(tasks, n) {
  const freq = new Array(26).fill(0);
  for (const task of tasks) {
    freq[task.charCodeAt(0) - 65]++;
  }

  const maxFreq = Math.max(...freq);
  // Count how many tasks have the maximum frequency
  const maxCount = freq.filter((f) => f === maxFreq).length;

  // Minimum intervals needed based on the most frequent task
  const minTime = (maxFreq - 1) * (n + 1) + maxCount;

  // The answer is at least the total number of tasks
  return Math.max(minTime, tasks.length);
}

// Example:
// leastInterval(["A","A","A","B","B","B"], 2) => 8
// A B _ A B _ A B => 8 intervals
//
// leastInterval(["A","A","A","B","B","B"], 0) => 6
// No cooldown, just execute all tasks
//
// leastInterval(["A","A","A","A","A","A","B","C","D","E","F","G"], 2) => 16
```

**Time Complexity:** O(n) where n is the number of tasks.
**Space Complexity:** O(1) -- at most 26 different task types.

---

## Summary Cheat Sheet

### Linked List Patterns

| Pattern | Technique | Example Problem |
|---------|-----------|-----------------|
| Reverse | Iterative 3-pointer | Reverse Linked List |
| Find middle | Fast/slow pointers | Palindrome Linked List |
| Detect cycle | Floyd's algorithm | Linked List Cycle |
| Merge sorted | Dummy head + compare | Merge Two Sorted Lists |
| Remove node | Fast pointer lead | Remove Nth From End |
| Deep copy | Hash map or interleave | Copy List with Random Pointer |
| Reorder | Split + reverse + merge | Reorder List |
| Sort | Merge sort | Sort List |

### Stack Patterns

| Pattern | Technique | Example Problem |
|---------|-----------|-----------------|
| Matching pairs | Push/pop matching | Valid Parentheses |
| Track state | Auxiliary stack or tuple | Min Stack |
| Next greater/smaller | Monotonic stack | Daily Temperatures |
| Expression evaluation | Operand/operator stacks | Reverse Polish Notation |
| Nested structures | Push context on bracket open | Decode String |
| Histogram areas | Monotonic increasing stack | Largest Rectangle |

### Queue Patterns

| Pattern | Technique | Example Problem |
|---------|-----------|-----------------|
| Level-by-level processing | BFS with level size | Level Order Traversal |
| Multi-source spread | BFS from all sources | Rotting Oranges |
| Sliding window max/min | Monotonic deque | Sliding Window Maximum |
| Top-k / kth element | Min/max heap | Kth Largest in Stream |
| Task scheduling | Greedy + frequency | Task Scheduler |

### Time Complexity Reference

| Operation | Array | Linked List | Stack | Queue | Heap |
|-----------|-------|-------------|-------|-------|------|
| Access by index | O(1) | O(n) | - | - | - |
| Insert at end | O(1)* | O(1)** | O(1) | O(1) | O(log n) |
| Insert at start | O(n) | O(1) | - | - | - |
| Delete at end | O(1) | O(n)*** | O(1) | - | O(log n) |
| Delete at start | O(n) | O(1) | - | O(1) | - |
| Search | O(n) | O(n) | O(n) | O(n) | O(n) |

\* Amortized for dynamic arrays.
\** With tail pointer.
\*** O(1) for doubly linked list.
