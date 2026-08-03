# Lesson 40: Rate Limiter (Sliding Window)

## Problem Statement

Implement a **rate limiter** that allows at most **N requests** per **time window** for a given client/user. If a request exceeds the limit, it should be rejected.

Design a `RateLimiter` class with a method:
- **`allowRequest(clientId)`**: Returns `true` if the request is allowed, `false` if rate limited.

### Examples

```
Rate limit: 3 requests per 10-second window

Time(s)   Client   allowRequest()   Reason
──────    ──────   ──────────────   ──────
  0       "A"      true             1st request (1/3)
  3       "A"      true             2nd request (2/3)
  7       "A"      true             3rd request (3/3)
  8       "A"      false            4th in window [0-10] -- rejected
 11       "A"      true             Window shifted: requests at 3,7 are in [1-11], only 2/3
  0       "B"      true             Different client, separate counter
```

**Real-world use cases:**
- API rate limiting (e.g., 100 requests per minute per API key)
- Login attempt throttling (e.g., 5 attempts per 15 minutes)
- Message sending limits (e.g., 30 messages per hour)
- DDoS protection

---

## Step-by-Step Approach

### Approach 1: Fixed Window Counter

1. Divide time into fixed windows (e.g., 0-60s, 60-120s, ...).
2. For each client, keep a counter for the current window.
3. If the current time falls in a new window, reset the counter.
4. If the counter exceeds the limit, reject the request.

**Pros:** Simple, O(1) time and space per client.
**Cons:** Burst at window boundaries. A user could make N requests at t=59 and N more at t=61, getting 2N in 2 seconds.

### Approach 2: Sliding Window Log

1. For each client, store a list (log) of all request timestamps.
2. On each request, remove timestamps older than `now - windowSize`.
3. If the remaining count is less than the limit, allow the request and add the timestamp.
4. Otherwise, reject.

**Pros:** Precise, no boundary burst issue.
**Cons:** O(n) space per client where n = number of requests in the window.

### Approach 3: Sliding Window Counter (Hybrid)

1. Keep counters for the current and previous fixed windows.
2. Estimate the count in the sliding window using a weighted average:
   `count = prev_count * overlap_fraction + current_count`
3. If the estimated count exceeds the limit, reject.

**Pros:** O(1) time and space per client, smoother than fixed window.
**Cons:** Approximate, not exact.

### Approach 4: Token Bucket

1. Each client has a bucket that holds up to N tokens.
2. Tokens are added at a fixed rate (N tokens per window).
3. Each request consumes one token. If the bucket is empty, reject.

**Pros:** Allows controlled bursts. Widely used in production.
**Cons:** Slightly more complex.

---

## Solution in JavaScript

### Approach 1: Fixed Window Counter

```javascript
class FixedWindowRateLimiter {
  constructor(maxRequests, windowSizeMs) {
    this.maxRequests = maxRequests;
    this.windowSizeMs = windowSizeMs;
    this.clients = new Map(); // clientId -> { count, windowStart }
  }

  allowRequest(clientId) {
    const now = Date.now();

    if (!this.clients.has(clientId)) {
      this.clients.set(clientId, { count: 1, windowStart: now });
      return true;
    }

    const client = this.clients.get(clientId);

    // Check if we're in a new window
    if (now - client.windowStart >= this.windowSizeMs) {
      client.count = 1;
      client.windowStart = now;
      return true;
    }

    // Same window: check limit
    if (client.count < this.maxRequests) {
      client.count++;
      return true;
    }

    return false;
  }
}
```

### Approach 2: Sliding Window Log

```javascript
class SlidingWindowLogLimiter {
  constructor(maxRequests, windowSizeMs) {
    this.maxRequests = maxRequests;
    this.windowSizeMs = windowSizeMs;
    this.clients = new Map(); // clientId -> [timestamp, ...]
  }

  allowRequest(clientId) {
    const now = Date.now();
    const windowStart = now - this.windowSizeMs;

    if (!this.clients.has(clientId)) {
      this.clients.set(clientId, []);
    }

    const timestamps = this.clients.get(clientId);

    // Remove timestamps outside the window
    while (timestamps.length > 0 && timestamps[0] <= windowStart) {
      timestamps.shift();
    }

    if (timestamps.length < this.maxRequests) {
      timestamps.push(now);
      return true;
    }

    return false;
  }
}
```

### Approach 3: Sliding Window Counter (Hybrid)

```javascript
class SlidingWindowCounterLimiter {
  constructor(maxRequests, windowSizeMs) {
    this.maxRequests = maxRequests;
    this.windowSizeMs = windowSizeMs;
    this.clients = new Map();
  }

  allowRequest(clientId) {
    const now = Date.now();

    if (!this.clients.has(clientId)) {
      this.clients.set(clientId, {
        prevCount: 0,
        currCount: 1,
        currWindowStart: now,
      });
      return true;
    }

    const client = this.clients.get(clientId);
    const elapsed = now - client.currWindowStart;

    // If we've moved past the current window entirely
    if (elapsed >= this.windowSizeMs * 2) {
      client.prevCount = 0;
      client.currCount = 0;
      client.currWindowStart = now;
    } else if (elapsed >= this.windowSizeMs) {
      // Moved into next window
      client.prevCount = client.currCount;
      client.currCount = 0;
      client.currWindowStart = client.currWindowStart + this.windowSizeMs;
    }

    // Calculate weighted estimate
    const elapsedInCurrent = now - client.currWindowStart;
    const overlapFraction = 1 - elapsedInCurrent / this.windowSizeMs;
    const estimatedCount =
      client.prevCount * overlapFraction + client.currCount;

    if (estimatedCount < this.maxRequests) {
      client.currCount++;
      return true;
    }

    return false;
  }
}
```

### Approach 4: Token Bucket

```javascript
class TokenBucketLimiter {
  constructor(maxTokens, refillRatePerSecond) {
    this.maxTokens = maxTokens;
    this.refillRate = refillRatePerSecond;
    this.clients = new Map();
  }

  allowRequest(clientId) {
    const now = Date.now() / 1000; // seconds

    if (!this.clients.has(clientId)) {
      this.clients.set(clientId, {
        tokens: this.maxTokens - 1, // consume one
        lastRefill: now,
      });
      return true;
    }

    const bucket = this.clients.get(clientId);

    // Refill tokens based on elapsed time
    const elapsed = now - bucket.lastRefill;
    const tokensToAdd = elapsed * this.refillRate;
    bucket.tokens = Math.min(this.maxTokens, bucket.tokens + tokensToAdd);
    bucket.lastRefill = now;

    if (bucket.tokens >= 1) {
      bucket.tokens -= 1;
      return true;
    }

    return false;
  }
}

// Usage: 10 requests per second, bucket holds up to 10
const limiter = new TokenBucketLimiter(10, 10);
```

---

## Solution in Python

### Approach 1: Fixed Window Counter

```python
import time


class FixedWindowRateLimiter:
    def __init__(self, max_requests: int, window_size: float):
        """window_size in seconds."""
        self.max_requests = max_requests
        self.window_size = window_size
        self.clients = {}  # client_id -> (count, window_start)

    def allow_request(self, client_id: str) -> bool:
        now = time.time()

        if client_id not in self.clients:
            self.clients[client_id] = [1, now]
            return True

        count, window_start = self.clients[client_id]

        if now - window_start >= self.window_size:
            self.clients[client_id] = [1, now]
            return True

        if count < self.max_requests:
            self.clients[client_id][0] += 1
            return True

        return False
```

### Approach 2: Sliding Window Log

```python
import time
from collections import defaultdict, deque


class SlidingWindowLogLimiter:
    def __init__(self, max_requests: int, window_size: float):
        self.max_requests = max_requests
        self.window_size = window_size
        self.clients = defaultdict(deque)  # client_id -> deque of timestamps

    def allow_request(self, client_id: str) -> bool:
        now = time.time()
        window_start = now - self.window_size

        timestamps = self.clients[client_id]

        # Remove expired timestamps (deque popleft is O(1))
        while timestamps and timestamps[0] <= window_start:
            timestamps.popleft()

        if len(timestamps) < self.max_requests:
            timestamps.append(now)
            return True

        return False
```

### Approach 3: Sliding Window Counter

```python
import time


class SlidingWindowCounterLimiter:
    def __init__(self, max_requests: int, window_size: float):
        self.max_requests = max_requests
        self.window_size = window_size
        self.clients = {}

    def allow_request(self, client_id: str) -> bool:
        now = time.time()

        if client_id not in self.clients:
            self.clients[client_id] = {
                "prev_count": 0,
                "curr_count": 1,
                "curr_window_start": now,
            }
            return True

        client = self.clients[client_id]
        elapsed = now - client["curr_window_start"]

        if elapsed >= self.window_size * 2:
            client["prev_count"] = 0
            client["curr_count"] = 0
            client["curr_window_start"] = now
        elif elapsed >= self.window_size:
            client["prev_count"] = client["curr_count"]
            client["curr_count"] = 0
            client["curr_window_start"] += self.window_size

        elapsed_in_current = now - client["curr_window_start"]
        overlap = 1 - elapsed_in_current / self.window_size
        estimated = client["prev_count"] * overlap + client["curr_count"]

        if estimated < self.max_requests:
            client["curr_count"] += 1
            return True

        return False
```

### Approach 4: Token Bucket

```python
import time


class TokenBucketLimiter:
    def __init__(self, max_tokens: int, refill_rate: float):
        """refill_rate: tokens per second."""
        self.max_tokens = max_tokens
        self.refill_rate = refill_rate
        self.clients = {}

    def allow_request(self, client_id: str) -> bool:
        now = time.time()

        if client_id not in self.clients:
            self.clients[client_id] = {
                "tokens": self.max_tokens - 1,
                "last_refill": now,
            }
            return True

        bucket = self.clients[client_id]

        # Refill tokens
        elapsed = now - bucket["last_refill"]
        bucket["tokens"] = min(
            self.max_tokens,
            bucket["tokens"] + elapsed * self.refill_rate
        )
        bucket["last_refill"] = now

        if bucket["tokens"] >= 1:
            bucket["tokens"] -= 1
            return True

        return False


# Usage
limiter = TokenBucketLimiter(max_tokens=5, refill_rate=1)  # 5 req, 1/sec refill
print(limiter.allow_request("user1"))  # True
```

---

## Walkthrough Example

### Sliding Window Log -- Step-by-Step Trace

Config: `maxRequests = 3`, `windowSize = 10 seconds`

```
Time(s)  Client  Action                              Log (after cleanup)    Result
───────  ──────  ──────────────────────────────────  ────────────────────   ──────
  0      "A"     Remove ts <= -10: none              []                     
                 len(0) < 3 -> allow, push 0         [0]                    true

  3      "A"     Remove ts <= -7: none               [0]
                 len(1) < 3 -> allow, push 3         [0, 3]                 true

  7      "A"     Remove ts <= -3: none               [0, 3]
                 len(2) < 3 -> allow, push 7         [0, 3, 7]              true

  8      "A"     Remove ts <= -2: none               [0, 3, 7]
                 len(3) >= 3 -> REJECT               [0, 3, 7]              false

  9      "A"     Remove ts <= -1: none               [0, 3, 7]
                 len(3) >= 3 -> REJECT               [0, 3, 7]              false

 11      "A"     Remove ts <= 1: remove 0            [3, 7]
                 len(2) < 3 -> allow, push 11        [3, 7, 11]             true

 14      "A"     Remove ts <= 4: remove 3            [7, 11]
                 len(2) < 3 -> allow, push 14        [7, 11, 14]            true

 15      "A"     Remove ts <= 5: none                [7, 11, 14]
                 len(3) >= 3 -> REJECT               [7, 11, 14]            false

 18      "A"     Remove ts <= 8: remove 7            [11, 14]
                 len(2) < 3 -> allow, push 18        [11, 14, 18]           true
```

### Token Bucket Trace

Config: `maxTokens = 3`, `refillRate = 0.5 tokens/sec`

```
Time(s)  Action                           Tokens Before  Refill  Tokens After  Result
───────  ───────────────────────────────  ─────────────  ──────  ────────────  ──────
  0      First request                    3.0 (init)     0       2.0           true
  1      Request (+0.5 refill)            2.0            +0.5    1.5           true
  2      Request (+0.5 refill)            1.5            +0.5    1.0           true
  3      Request (+0.5 refill)            1.0            +0.5    0.5           false
                                                                  (< 1 token)
  5      Request (+1.0 refill)            0.5            +1.0    0.5           true
                                                                  (1.5 -> consume -> 0.5)
```

---

## Complexity Analysis

| Algorithm | Time per Request | Space per Client | Precision | Burst Handling |
|---|---|---|---|---|
| Fixed Window | O(1) | O(1) | Low | Poor (boundary burst) |
| Sliding Window Log | O(1) amortized* | O(n) | Exact | Perfect |
| Sliding Window Counter | O(1) | O(1) | Approximate | Good |
| Token Bucket | O(1) | O(1) | Exact for tokens | Allows controlled bursts |

*Cleanup of expired timestamps is amortized O(1) since each timestamp is added and removed exactly once. Worst case for a single call is O(n).

| Consideration | Detail |
|---|---|
| Memory cleanup | Periodically remove inactive clients from the map |
| Distributed systems | Use Redis with MULTI/EXEC or Lua scripts for atomic operations |
| Thread safety | Wrap in mutex/lock for concurrent access |
| HTTP headers | Return `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `Retry-After` |

---

## Key Takeaways

1. **Know all four algorithms and their trade-offs.** In system design interviews, the sliding window counter or token bucket are usually the expected answers. Fixed window is too simple; sliding log is too expensive at scale.

2. **Token bucket is the industry standard.** AWS, Stripe, and most API providers use token bucket or a variant (leaky bucket). It naturally handles bursty traffic while maintaining an average rate.

3. **In a distributed system, the challenge moves from algorithm to storage.** A single-server rate limiter is straightforward. For distributed systems, you need:
   - Centralized store (Redis) for shared counters
   - Atomic increment operations (Lua scripting in Redis)
   - Handling clock skew between servers

4. **Use `deque` in Python for the sliding window log** -- `popleft()` is O(1) compared to `list.pop(0)` which is O(n).

5. **Common interview follow-ups:**
   - "How would you rate limit across multiple servers?" -- Centralized Redis store with atomic operations.
   - "How do you handle different rate limits for different tiers?" -- Map of tier to config, look up client tier.
   - "What HTTP status code for rate limiting?" -- 429 Too Many Requests with `Retry-After` header.
   - "How do you prevent memory leaks from inactive clients?" -- Background cleanup job or TTL on entries.

6. **Practical implementation tip:** In production, use existing libraries (e.g., `express-rate-limit` for Node.js, `django-ratelimit` for Python) rather than building from scratch. But understanding the internals is essential for interviews and debugging.
