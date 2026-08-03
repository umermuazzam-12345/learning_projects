# ============================================
# ASYNC PYTHON - A Guide for JS Developers
# ============================================

# Run this file: python 05_async.py

# In JS: Promises, async/await, callbacks, event loop
# In Python: asyncio, async/await (very similar syntax!)
# Key difference: Python async is OPT-IN, JS is async by default


import asyncio
import time


# ---- 1. SYNC vs ASYNC (understanding the difference) ----

# Synchronous — blocks everything (Python default)
def sync_task(name, seconds):
    print(f"[SYNC] {name} starting...")
    time.sleep(seconds)  # Blocks the entire program
    print(f"[SYNC] {name} done after {seconds}s")
    return f"{name} result"


# Asynchronous — doesn't block (like JS async functions)
async def async_task(name, seconds):
    print(f"[ASYNC] {name} starting...")
    await asyncio.sleep(seconds)  # Non-blocking sleep
    print(f"[ASYNC] {name} done after {seconds}s")
    return f"{name} result"


# ---- 2. RUNNING ASYNC CODE ----

# In JS: async functions return Promises automatically
# In Python: async functions return Coroutines — need asyncio.run()

async def main_basic():
    # Sequential (like await in JS — one at a time)
    result1 = await async_task("Task A", 1)
    result2 = await async_task("Task B", 1)
    print(f"Results: {result1}, {result2}")
    # Total time: ~2 seconds (sequential)

print("--- Sequential Execution ---")
asyncio.run(main_basic())


# ---- 3. CONCURRENT EXECUTION (like Promise.all) ----

async def main_concurrent():
    # Run tasks concurrently (like Promise.all in JS)
    results = await asyncio.gather(
        async_task("Task X", 2),
        async_task("Task Y", 1),
        async_task("Task Z", 1),
    )
    print(f"All results: {results}")
    # Total time: ~2 seconds (concurrent, not 4!)

print("\n--- Concurrent Execution (gather) ---")
asyncio.run(main_concurrent())


# ---- 4. TASKS (like individual Promises) ----

async def main_tasks():
    # Create tasks (like creating Promises without awaiting)
    task1 = asyncio.create_task(async_task("Worker 1", 2))
    task2 = asyncio.create_task(async_task("Worker 2", 1))

    # Both start running immediately after creation!
    print("Tasks created, doing other work...")

    # Now await them when you need results
    result1 = await task1
    result2 = await task2
    print(f"Task results: {result1}, {result2}")

print("\n--- Tasks ---")
asyncio.run(main_tasks())


# ---- 5. ASYNC EQUIVALENTS OF JS PATTERNS ----

# Promise.all = asyncio.gather()
async def promise_all_example():
    results = await asyncio.gather(
        async_task("A", 1),
        async_task("B", 1),
    )
    return results

# Promise.race = asyncio.wait() with FIRST_COMPLETED
async def promise_race_example():
    tasks = [
        asyncio.create_task(async_task("Fast", 1)),
        asyncio.create_task(async_task("Slow", 3)),
    ]
    done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)

    for task in done:
        print(f"Winner: {task.result()}")

    # Cancel remaining tasks (clean up)
    for task in pending:
        task.cancel()

print("\n--- Promise.race equivalent ---")
asyncio.run(promise_race_example())


# Promise.allSettled = asyncio.gather(return_exceptions=True)
async def promise_all_settled():
    results = await asyncio.gather(
        async_task("Good", 1),
        failing_task(),          # This will fail
        async_task("Also Good", 1),
        return_exceptions=True   # Don't stop on failure!
    )
    for r in results:
        if isinstance(r, Exception):
            print(f"Failed: {r}")
        else:
            print(f"Success: {r}")

async def failing_task():
    raise ValueError("Something went wrong!")

print("\n--- Promise.allSettled equivalent ---")
asyncio.run(promise_all_settled())


# ---- 6. ASYNC ERROR HANDLING ----
# Same as JS — try/except with async/await

async def risky_operation():
    await asyncio.sleep(0.5)
    raise ConnectionError("Server unreachable")

async def main_error_handling():
    try:
        result = await risky_operation()
    except ConnectionError as e:
        print(f"Caught error: {e}")
    finally:
        print("Cleanup done")

print("\n--- Async Error Handling ---")
asyncio.run(main_error_handling())


# ---- 7. TIMEOUTS (like AbortController timeout in JS) ----

async def slow_operation():
    await asyncio.sleep(10)  # Takes 10 seconds
    return "Done!"

async def main_timeout():
    try:
        # Cancel if takes more than 2 seconds
        result = await asyncio.wait_for(slow_operation(), timeout=2.0)
        print(result)
    except asyncio.TimeoutError:
        print("Operation timed out!")

print("\n--- Timeouts ---")
asyncio.run(main_timeout())


# ---- 8. ASYNC GENERATORS (like async iterators in JS) ----

async def number_stream(n):
    """Like an async generator in JS — yields values over time"""
    for i in range(n):
        await asyncio.sleep(0.3)
        yield i  # Same keyword as JS generators

async def main_async_gen():
    # 'async for' = 'for await...of' in JS
    async for num in number_stream(5):
        print(f"Received: {num}")

print("\n--- Async Generators ---")
asyncio.run(main_async_gen())


# ---- 9. ASYNC CONTEXT MANAGERS ----
# Like using 'with' but for async resources (DB connections, HTTP sessions)

class AsyncDBConnection:
    async def __aenter__(self):
        print("Opening DB connection...")
        await asyncio.sleep(0.5)  # Simulate connection
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        print("Closing DB connection...")
        await asyncio.sleep(0.2)  # Simulate cleanup

    async def query(self, sql):
        await asyncio.sleep(0.3)
        return f"Results for: {sql}"

async def main_context():
    async with AsyncDBConnection() as db:
        result = await db.query("SELECT * FROM users")
        print(result)
    # Connection auto-closed here!

print("\n--- Async Context Managers ---")
asyncio.run(main_context())


# ---- 10. SEMAPHORES (rate limiting — no direct JS equivalent) ----

async def fetch_url(url, semaphore):
    async with semaphore:  # Only N tasks can enter at once
        print(f"Fetching {url}...")
        await asyncio.sleep(1)  # Simulate HTTP request
        print(f"Done: {url}")
        return f"Data from {url}"

async def main_semaphore():
    # Limit to 2 concurrent requests (like a connection pool)
    semaphore = asyncio.Semaphore(2)

    urls = [f"https://api.example.com/{i}" for i in range(5)]
    tasks = [fetch_url(url, semaphore) for url in urls]
    results = await asyncio.gather(*tasks)
    print(f"Got {len(results)} results")

print("\n--- Semaphores (Rate Limiting) ---")
asyncio.run(main_semaphore())


# ---- 11. KEY DIFFERENCES: JS async vs Python async ----
#
# | Concept              | JavaScript             | Python                        |
# |----------------------|------------------------|-------------------------------|
# | Async function       | async function f()     | async def f():                |
# | Await                | await promise          | await coroutine               |
# | Run async            | Just call it (auto)    | asyncio.run(main())           |
# | Parallel             | Promise.all([])        | asyncio.gather()              |
# | Race                 | Promise.race([])       | asyncio.wait(FIRST_COMPLETED) |
# | All settled          | Promise.allSettled([]) | gather(return_exceptions=True)|
# | Create task          | const p = fetch()      | asyncio.create_task()         |
# | Timeout              | AbortController        | asyncio.wait_for(timeout=)    |
# | Async iterator       | for await...of         | async for...in                |
# | Sleep                | setTimeout + Promise   | asyncio.sleep()               |
# | Event loop           | Built-in (always on)   | Opt-in (asyncio.run)          |
#
# IMPORTANT: In Python, you CANNOT just call async functions like regular ones.
# You MUST use asyncio.run() or await them from another async function.
# In JS, async functions auto-return Promises that the event loop handles.


print("\n✅ You've covered Async Python! Next up: Decorators & Generators")
