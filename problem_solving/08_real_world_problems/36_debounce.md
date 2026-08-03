# Lesson 36: Debounce Function

## Problem Statement

Implement a **debounce** function that delays invoking a provided function until after a specified wait time (in milliseconds) has elapsed since the **last** time the debounced function was called.

If the debounced function is called again before the wait time expires, the previous timer is cancelled and a new one starts. The function only fires once the caller stops calling it for the full wait duration.

### Examples

```
const debouncedSearch = debounce(search, 300);

debouncedSearch("h");        // timer starts (300ms)
debouncedSearch("he");       // timer resets (300ms)
debouncedSearch("hel");      // timer resets (300ms)
debouncedSearch("hell");     // timer resets (300ms)
debouncedSearch("hello");    // timer resets (300ms)
// ... 300ms of silence ...
// search("hello") is called exactly once
```

**Real-world use cases:**

| Use Case | Why Debounce? |
|---|---|
| Search-as-you-type input | Avoid API call on every keystroke |
| Window resize handler | Recalculate layout only after user stops resizing |
| Save draft to server | Auto-save only after user pauses typing |
| Button click guard | Prevent double-submit on rapid clicks |

---

## Step-by-Step Approach

### Approach 1: Closure + setTimeout (Standard)

1. Return a new function that wraps the original.
2. Inside the wrapper, keep a reference to a `timerId` via closure.
3. Each time the wrapper is called, clear any existing timer with `clearTimeout`.
4. Start a new timer with `setTimeout` for the specified delay.
5. When the timer fires, invoke the original function with the most recent arguments.

### Approach 2: With Immediate / Leading Edge Option

1. Same as Approach 1, but add an `immediate` flag.
2. If `immediate` is true, invoke the function on the **leading edge** (first call) instead of the trailing edge.
3. Subsequent calls during the wait period are ignored.
4. After the wait period expires with no calls, the next call triggers immediately again.

### Approach 3: With Cancel and Flush

1. Attach a `cancel()` method to the returned function to clear any pending timer.
2. Attach a `flush()` method to immediately invoke the pending function call.

---

## Solution in JavaScript

### Basic Debounce

```javascript
function debounce(func, wait) {
  let timerId = null;

  return function (...args) {
    // Preserve the calling context
    const context = this;

    // Clear previous timer
    clearTimeout(timerId);

    // Set a new timer
    timerId = setTimeout(() => {
      func.apply(context, args);
    }, wait);
  };
}
```

### With Leading Edge (Immediate) Option

```javascript
function debounce(func, wait, immediate = false) {
  let timerId = null;

  return function (...args) {
    const context = this;
    const callNow = immediate && timerId === null;

    clearTimeout(timerId);

    timerId = setTimeout(() => {
      timerId = null;
      if (!immediate) {
        func.apply(context, args);
      }
    }, wait);

    if (callNow) {
      func.apply(context, args);
    }
  };
}
```

### Full-Featured (with Cancel and Flush)

```javascript
function debounce(func, wait, immediate = false) {
  let timerId = null;
  let lastArgs = null;
  let lastContext = null;

  function debounced(...args) {
    lastArgs = args;
    lastContext = this;
    const callNow = immediate && timerId === null;

    clearTimeout(timerId);

    timerId = setTimeout(() => {
      timerId = null;
      if (!immediate) {
        func.apply(lastContext, lastArgs);
        lastArgs = null;
        lastContext = null;
      }
    }, wait);

    if (callNow) {
      func.apply(lastContext, lastArgs);
    }
  }

  debounced.cancel = function () {
    clearTimeout(timerId);
    timerId = null;
    lastArgs = null;
    lastContext = null;
  };

  debounced.flush = function () {
    if (timerId !== null) {
      clearTimeout(timerId);
      func.apply(lastContext, lastArgs);
      timerId = null;
      lastArgs = null;
      lastContext = null;
    }
  };

  return debounced;
}

// Usage
const input = document.getElementById("search");
const debouncedSearch = debounce((query) => {
  console.log("Searching for:", query);
  // fetch(`/api/search?q=${query}`)...
}, 300);

input.addEventListener("input", (e) => debouncedSearch(e.target.value));
```

---

## Solution in Python

### Using threading.Timer

```python
import threading


class Debounce:
    def __init__(self, func, wait):
        """
        func: the function to debounce
        wait: delay in seconds (e.g., 0.3 for 300ms)
        """
        self.func = func
        self.wait = wait
        self.timer = None
        self.lock = threading.Lock()

    def __call__(self, *args, **kwargs):
        with self.lock:
            # Cancel any existing timer
            if self.timer is not None:
                self.timer.cancel()

            # Start a new timer
            self.timer = threading.Timer(
                self.wait,
                self._execute,
                args=args,
                kwargs=kwargs
            )
            self.timer.start()

    def _execute(self, *args, **kwargs):
        self.func(*args, **kwargs)

    def cancel(self):
        with self.lock:
            if self.timer is not None:
                self.timer.cancel()
                self.timer = None

    def flush(self):
        """Immediately invoke the pending call."""
        with self.lock:
            if self.timer is not None:
                self.timer.cancel()
                # We cannot recover the args from timer easily,
                # so store them
                self.timer = None


# Improved version that stores last call args
class DebounceFull:
    def __init__(self, func, wait):
        self.func = func
        self.wait = wait
        self.timer = None
        self.lock = threading.Lock()
        self.last_args = None
        self.last_kwargs = None

    def __call__(self, *args, **kwargs):
        with self.lock:
            self.last_args = args
            self.last_kwargs = kwargs

            if self.timer is not None:
                self.timer.cancel()

            self.timer = threading.Timer(self.wait, self._execute)
            self.timer.start()

    def _execute(self):
        with self.lock:
            args = self.last_args
            kwargs = self.last_kwargs
            self.timer = None
        self.func(*args, **kwargs)

    def cancel(self):
        with self.lock:
            if self.timer is not None:
                self.timer.cancel()
                self.timer = None

    def flush(self):
        with self.lock:
            if self.timer is not None:
                self.timer.cancel()
                self.timer = None
                args = self.last_args
                kwargs = self.last_kwargs
        if args is not None:
            self.func(*args, **kwargs)


# Decorator version
def debounce(wait):
    def decorator(func):
        return DebounceFull(func, wait)
    return decorator


# Usage
@debounce(0.3)
def search(query):
    print(f"Searching for: {query}")

search("h")
search("he")
search("hel")
search("hello")
# After 0.3 seconds of silence, prints: "Searching for: hello"
```

### Simple asyncio Version

```python
import asyncio


def debounce_async(wait):
    def decorator(func):
        task = None

        async def wrapper(*args, **kwargs):
            nonlocal task
            if task is not None:
                task.cancel()

            async def delayed():
                await asyncio.sleep(wait)
                await func(*args, **kwargs)

            task = asyncio.create_task(delayed())

        return wrapper
    return decorator


# Usage
@debounce_async(0.3)
async def search(query):
    print(f"Searching for: {query}")
```

---

## Walkthrough Example

Trace of the basic JavaScript debounce with `wait = 300ms`:

```
Time(ms)  Action                         timerId    Pending Call
────────  ─────────────────────────────  ─────────  ──────────────────
   0      debouncedSearch("h")           timer_1    search("h") @ 300ms
 100      debouncedSearch("he")          timer_2    search("he") @ 400ms
                                         (timer_1 cleared)
 200      debouncedSearch("hel")         timer_3    search("hel") @ 500ms
                                         (timer_2 cleared)
 250      debouncedSearch("hello")       timer_4    search("hello") @ 550ms
                                         (timer_3 cleared)
 550      timer_4 fires!                 null       search("hello") executes
```

**Step-by-step for calls at t=0, t=100, t=200, t=250:**

1. **t=0**: `debouncedSearch("h")` called.
   - `timerId` is null, no timer to clear.
   - Set `timerId = setTimeout(search("h"), 300)` -> fires at t=300.

2. **t=100**: `debouncedSearch("he")` called.
   - `clearTimeout(timerId)` cancels the t=300 fire.
   - Set `timerId = setTimeout(search("he"), 300)` -> fires at t=400.

3. **t=200**: `debouncedSearch("hel")` called.
   - `clearTimeout(timerId)` cancels the t=400 fire.
   - Set `timerId = setTimeout(search("hel"), 300)` -> fires at t=500.

4. **t=250**: `debouncedSearch("hello")` called.
   - `clearTimeout(timerId)` cancels the t=500 fire.
   - Set `timerId = setTimeout(search("hello"), 300)` -> fires at t=550.

5. **t=550**: Timer fires. `search("hello")` is invoked once.

**Result:** `search` was called exactly **1 time** with `"hello"` instead of 4 times.

---

## Complexity Analysis

| Aspect | Value | Notes |
|---|---|---|
| Time per call | O(1) | clearTimeout + setTimeout are O(1) |
| Space | O(1) | One timer reference, one set of saved args |
| Actual function calls | 1 per burst | Only fires once after silence period |
| Timer overhead | Minimal | Browser/runtime manages timer efficiently |

| Approach | Pros | Cons |
|---|---|---|
| Basic (trailing edge) | Simple, covers most use cases | First call is always delayed |
| Leading edge (immediate) | Instant first response | Slightly more complex logic |
| Full-featured | Cancel/flush support | More code to maintain |

---

## Key Takeaways

1. **Debounce delays execution** until after a quiet period. Every new call resets the timer. This is different from **throttle**, which ensures a function runs at most once per interval.

2. **Closures are the core mechanism** in JavaScript. The returned function closes over `timerId` and the original `func`, allowing it to manage state across calls.

3. **Preserve `this` context** by using `func.apply(context, args)`. Arrow functions in event handlers can mask this issue, but a robust debounce must handle it.

4. **Python requires threading** because there is no built-in setTimeout. Use `threading.Timer` for synchronous code or `asyncio` for async code. Always use a lock for thread safety.

5. **Common interview follow-ups:**
   - "What is the difference between debounce and throttle?" -- Debounce waits for silence; throttle limits frequency.
   - "How would you add a `maxWait` option?" -- If the total elapsed time exceeds `maxWait`, invoke immediately regardless.
   - "How would you handle the return value?" -- Return a Promise that resolves when the function finally fires.

6. **Testing debounce** requires either fake timers (Jest `useFakeTimers()`) or actual async waits. Always test: single call, rapid calls, cancel, and flush.
