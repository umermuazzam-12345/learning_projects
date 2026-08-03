# Lesson 39: Implement a Simple LRU Cache

## Problem Statement

Design and implement a **Least Recently Used (LRU) Cache** data structure that supports the following operations, both in **O(1) time**:

- **`get(key)`**: Return the value associated with the key if it exists, otherwise return -1. Mark the key as recently used.
- **`put(key, value)`**: Insert or update the key-value pair. If the cache exceeds its capacity, **evict the least recently used** item before inserting.

### Examples

```
LRUCache cache = new LRUCache(2);  // capacity = 2

cache.put(1, 1);      // cache: {1=1}
cache.put(2, 2);      // cache: {1=1, 2=2}
cache.get(1);          // returns 1, cache: {2=2, 1=1}  (1 is now most recent)
cache.put(3, 3);       // evicts key 2, cache: {1=1, 3=3}
cache.get(2);          // returns -1 (not found, was evicted)
cache.put(4, 4);       // evicts key 1, cache: {3=3, 4=4}
cache.get(1);          // returns -1
cache.get(3);          // returns 3, cache: {4=4, 3=3}
cache.get(4);          // returns 4, cache: {3=3, 4=4}
```

**Why O(1)?**
- **Hash map** provides O(1) lookup by key.
- **Doubly linked list** provides O(1) insertion, deletion, and reordering.

---

## Step-by-Step Approach

### Approach 1: Hash Map + Doubly Linked List (Classic)

1. Maintain a doubly linked list where the **head** is the least recently used and the **tail** is the most recently used.
2. Maintain a hash map from key to the linked list node.
3. **get(key):**
   - If key is not in the map, return -1.
   - Otherwise, move the node to the tail (most recent) and return its value.
4. **put(key, value):**
   - If key already exists, update the value and move to tail.
   - If at capacity, remove the head node (LRU) and delete it from the map.
   - Create a new node, add to the tail, and store in the map.

### Approach 2: Using Built-in Ordered Structures

- **Python**: Use `collections.OrderedDict` which maintains insertion order and supports `move_to_end()`.
- **JavaScript**: Use `Map` which preserves insertion order. Delete and re-insert to mark as recent.

### Approach 3: Array-Based (Simple but O(n))

- Store entries in an array. On access, move to the end. On eviction, remove from the front.
- Simple but O(n) for moves. Only suitable for very small caches.

---

## Solution in JavaScript

### Approach 1: Hash Map + Doubly Linked List

```javascript
class Node {
  constructor(key, value) {
    this.key = key;
    this.value = value;
    this.prev = null;
    this.next = null;
  }
}

class LRUCache {
  constructor(capacity) {
    this.capacity = capacity;
    this.map = new Map();  // key -> Node

    // Dummy head and tail to avoid null checks
    this.head = new Node(0, 0);  // LRU end
    this.tail = new Node(0, 0);  // MRU end
    this.head.next = this.tail;
    this.tail.prev = this.head;
  }

  // Remove a node from the linked list
  _remove(node) {
    node.prev.next = node.next;
    node.next.prev = node.prev;
  }

  // Add a node right before tail (most recently used position)
  _addToTail(node) {
    node.prev = this.tail.prev;
    node.next = this.tail;
    this.tail.prev.next = node;
    this.tail.prev = node;
  }

  get(key) {
    if (!this.map.has(key)) {
      return -1;
    }

    const node = this.map.get(key);

    // Move to most recently used position
    this._remove(node);
    this._addToTail(node);

    return node.value;
  }

  put(key, value) {
    // If key exists, remove the old node
    if (this.map.has(key)) {
      this._remove(this.map.get(key));
      this.map.delete(key);
    }

    // Create new node and add to tail
    const newNode = new Node(key, value);
    this._addToTail(newNode);
    this.map.set(key, newNode);

    // If over capacity, evict LRU (node after dummy head)
    if (this.map.size > this.capacity) {
      const lru = this.head.next;
      this._remove(lru);
      this.map.delete(lru.key);
    }
  }
}
```

### Approach 2: Using JavaScript Map

```javascript
class LRUCacheMap {
  constructor(capacity) {
    this.capacity = capacity;
    this.cache = new Map();
  }

  get(key) {
    if (!this.cache.has(key)) {
      return -1;
    }

    // Delete and re-insert to move to end (most recent)
    const value = this.cache.get(key);
    this.cache.delete(key);
    this.cache.set(key, value);
    return value;
  }

  put(key, value) {
    // Delete first to reset insertion order
    if (this.cache.has(key)) {
      this.cache.delete(key);
    }

    this.cache.set(key, value);

    // Evict oldest (first entry in Map)
    if (this.cache.size > this.capacity) {
      const oldestKey = this.cache.keys().next().value;
      this.cache.delete(oldestKey);
    }
  }
}
```

---

## Solution in Python

### Approach 1: Hash Map + Doubly Linked List

```python
class Node:
    def __init__(self, key=0, value=0):
        self.key = key
        self.value = value
        self.prev = None
        self.next = None


class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = {}  # key -> Node

        # Dummy head (LRU end) and tail (MRU end)
        self.head = Node()
        self.tail = Node()
        self.head.next = self.tail
        self.tail.prev = self.head

    def _remove(self, node: Node):
        """Remove node from linked list."""
        node.prev.next = node.next
        node.next.prev = node.prev

    def _add_to_tail(self, node: Node):
        """Add node right before tail (MRU position)."""
        node.prev = self.tail.prev
        node.next = self.tail
        self.tail.prev.next = node
        self.tail.prev = node

    def get(self, key: int) -> int:
        if key not in self.cache:
            return -1

        node = self.cache[key]
        self._remove(node)
        self._add_to_tail(node)
        return node.value

    def put(self, key: int, value: int) -> None:
        if key in self.cache:
            self._remove(self.cache[key])
            del self.cache[key]

        node = Node(key, value)
        self._add_to_tail(node)
        self.cache[key] = node

        if len(self.cache) > self.capacity:
            lru = self.head.next
            self._remove(lru)
            del self.cache[lru.key]
```

### Approach 2: Using OrderedDict

```python
from collections import OrderedDict


class LRUCacheOrdered:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = OrderedDict()

    def get(self, key: int) -> int:
        if key not in self.cache:
            return -1

        # Move to end (most recently used)
        self.cache.move_to_end(key)
        return self.cache[key]

    def put(self, key: int, value: int) -> None:
        if key in self.cache:
            self.cache.move_to_end(key)

        self.cache[key] = value

        if len(self.cache) > self.capacity:
            # popitem(last=False) removes the first item (LRU)
            self.cache.popitem(last=False)
```

---

## Walkthrough Example

Cache capacity = 2. Trace every operation.

```
Operation       Map State           Linked List (head <-> ... <-> tail)    Return
─────────────   ──────────────────  ─────────────────────────────────────  ──────
put(1, 1)       {1: Node(1,1)}      HEAD <-> (1,1) <-> TAIL               -
put(2, 2)       {1: Node(1,1),      HEAD <-> (1,1) <-> (2,2) <-> TAIL     -
                 2: Node(2,2)}
get(1)          {1: Node(1,1),      HEAD <-> (2,2) <-> (1,1) <-> TAIL     1
                 2: Node(2,2)}       [moved (1,1) to tail]
put(3, 3)       {1: Node(1,1),      HEAD <-> (1,1) <-> (3,3) <-> TAIL     -
                 3: Node(3,3)}       [evicted (2,2) from head]
get(2)          (unchanged)         (unchanged)                            -1
put(4, 4)       {3: Node(3,3),      HEAD <-> (3,3) <-> (4,4) <-> TAIL     -
                 4: Node(4,4)}       [evicted (1,1) from head]
get(1)          (unchanged)         (unchanged)                            -1
get(3)          {3: Node(3,3),      HEAD <-> (4,4) <-> (3,3) <-> TAIL     3
                 4: Node(4,4)}       [moved (3,3) to tail]
get(4)          {3: Node(3,3),      HEAD <-> (3,3) <-> (4,4) <-> TAIL     4
                 4: Node(4,4)}       [moved (4,4) to tail]
```

**Detailed trace of `put(3, 3)` (eviction):**

```
1. Key 3 not in map -> skip removal of existing
2. Create Node(3, 3)
3. Add to tail:
   Before: HEAD <-> (2,2) <-> (1,1) <-> TAIL
   After:  HEAD <-> (2,2) <-> (1,1) <-> (3,3) <-> TAIL
4. map.set(3, Node(3,3))  -> map size = 3
5. Size (3) > capacity (2) -> evict!
6. LRU = head.next = Node(2,2)
7. Remove Node(2,2) from list:
   After:  HEAD <-> (1,1) <-> (3,3) <-> TAIL
8. Delete key 2 from map -> map size = 2
```

---

## Complexity Analysis

| Operation | HashMap + DLL | OrderedDict / Map | Array-Based |
|---|---|---|---|
| get | O(1) | O(1) | O(n) |
| put | O(1) | O(1)* | O(n) |
| Space | O(capacity) | O(capacity) | O(capacity) |

*OrderedDict `move_to_end` is amortized O(1).

| Component | Purpose |
|---|---|
| Hash Map | O(1) key lookup to find the node |
| Doubly Linked List | O(1) removal and insertion (no shifting) |
| Dummy Head/Tail | Eliminates null checks at boundaries |
| Key stored in Node | Needed to delete the map entry when evicting by node |

**Why not a singly linked list?**

| Operation | Singly Linked | Doubly Linked |
|---|---|---|
| Remove a node (given reference) | O(n) -- need to find prev | O(1) -- prev pointer available |
| Insert at tail | O(1) with tail pointer | O(1) with tail pointer |

---

## Key Takeaways

1. **The core insight is combining two data structures.** Neither a hash map nor a linked list alone provides O(1) for both lookup and ordering. Together they do: the map gives O(1) access, and the doubly linked list gives O(1) reordering.

2. **Dummy sentinel nodes simplify edge cases enormously.** Without them, you need special handling for inserting into an empty list, removing the only node, and updating head/tail pointers. With dummies, every real node always has valid prev and next pointers.

3. **Store the key inside the node.** When evicting the LRU node (head.next), you need the key to delete it from the hash map. Forgetting this is a common interview mistake.

4. **For production code, use built-ins:** `OrderedDict` in Python, `Map` in JavaScript, or `LinkedHashMap` in Java. But implement the DLL version in interviews to demonstrate understanding.

5. **LRU cache is LeetCode #146** and appears frequently in interviews at top companies. Variants include:
   - LRU with TTL (time-to-live for each entry)
   - LFU cache (Least Frequently Used)
   - Thread-safe LRU cache (add a mutex/lock)

6. **Real-world applications:**
   - Browser cache, DNS cache, database query cache
   - `functools.lru_cache` in Python uses this pattern
   - CDN edge caching, OS page replacement
