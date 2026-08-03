# ============================================
# DECORATORS & GENERATORS - Essential for LangChain
# ============================================

# Run this file: python 06_decorators_generators.py
# These concepts appear EVERYWHERE in LangChain & AI libraries


# ---- 1. DECORATORS (no JS equivalent — Python superpower) ----
# A decorator wraps a function to add behavior — like middleware in Express!

import time

# Basic decorator
def timer(func):
    """Measures how long a function takes — you'll use this a lot in AI"""
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        elapsed = time.time() - start
        print(f"⏱ {func.__name__} took {elapsed:.4f}s")
        return result
    return wrapper

@timer  # Same as: slow_function = timer(slow_function)
def slow_function():
    time.sleep(0.5)
    return "Done!"

result = slow_function()  # Automatically timed!


# ---- 2. DECORATOR WITH ARGUMENTS ----
def retry(max_attempts=3):
    """Retry on failure — essential for API calls to LLMs"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    print(f"  Attempt {attempt}/{max_attempts} failed: {e}")
                    if attempt == max_attempts:
                        raise
        return wrapper
    return decorator

@retry(max_attempts=3)
def unreliable_api_call():
    import random
    if random.random() < 0.7:
        raise ConnectionError("API timeout")
    return "Success!"

print("\n--- Retry Decorator ---")
try:
    print(unreliable_api_call())
except ConnectionError:
    print("All attempts failed")


# ---- 3. COMMON BUILT-IN DECORATORS ----
from functools import lru_cache, wraps

# @lru_cache — memoization (cache results of expensive calls)
# VERY useful for caching LLM/embedding responses
@lru_cache(maxsize=128)
def expensive_computation(n):
    print(f"  Computing for {n}...")
    time.sleep(0.3)
    return n ** 2

print("\n--- LRU Cache ---")
print(expensive_computation(5))  # Computes
print(expensive_computation(5))  # Returns cached — instant!
print(expensive_computation(10)) # Computes new

# @wraps — preserves original function metadata
def my_decorator(func):
    @wraps(func)  # Without this, func.__name__ would be "wrapper"
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper


# ---- 4. CLASS-BASED DECORATORS ----
class CountCalls:
    """Track how many times a function is called"""
    def __init__(self, func):
        self.func = func
        self.count = 0

    def __call__(self, *args, **kwargs):
        self.count += 1
        print(f"  {self.func.__name__} called {self.count} time(s)")
        return self.func(*args, **kwargs)

@CountCalls
def say_hello(name):
    return f"Hello, {name}!"

print("\n--- Class Decorator ---")
say_hello("Alice")
say_hello("Bob")
say_hello("Charlie")


# ---- 5. GENERATORS (like JS generators — function*) ----
# Produce values one at a time — memory efficient for large datasets

# Regular function — loads everything into memory
def get_squares_list(n):
    result = []
    for i in range(n):
        result.append(i ** 2)
    return result  # All in memory at once

# Generator — yields one at a time (lazy evaluation)
def get_squares_gen(n):
    for i in range(n):
        yield i ** 2  # Pauses here, resumes on next()

print("\n--- Generators ---")
# Generator produces values on demand
gen = get_squares_gen(5)
print(next(gen))  # 0
print(next(gen))  # 1
print(next(gen))  # 4

# Loop through remaining
for sq in gen:
    print(sq)  # 9, 16

# Why generators matter for AI:
# Processing millions of text documents? Don't load all into memory!
def read_large_dataset(filename):
    """Process data line by line — handles files of ANY size"""
    with open(filename, "r") as f:
        for line in f:
            yield line.strip()


# ---- 6. GENERATOR EXPRESSIONS (one-liner generators) ----
# Like list comprehension but with () instead of []

squares_list = [x**2 for x in range(1000000)]  # 1M items in memory
squares_gen = (x**2 for x in range(1000000))   # Almost zero memory!

print(f"\nList size: {squares_list.__sizeof__()} bytes")
print(f"Generator size: {squares_gen.__sizeof__()} bytes")  # Tiny!

# Use generators when you only need to iterate once
total = sum(x**2 for x in range(100))  # No extra memory
print(f"Sum of squares: {total}")


# ---- 7. yield from (delegating generators) ----
def chunk_generator(data, chunk_size):
    """Yield data in chunks — common in batch processing for AI"""
    for i in range(0, len(data), chunk_size):
        yield data[i:i + chunk_size]

print("\n--- Chunking (common in AI) ---")
documents = [f"doc_{i}" for i in range(10)]
for batch in chunk_generator(documents, 3):
    print(f"Processing batch: {batch}")


# ---- 8. PRACTICAL: DECORATOR + GENERATOR COMBO ----
# This pattern appears in LangChain streaming responses

def stream_logger(func):
    """Log each chunk from a streaming response"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"[Stream Start] {func.__name__}")
        for chunk in func(*args, **kwargs):
            print(f"  [Chunk] {chunk}")
            yield chunk
        print(f"[Stream End]")
    return wrapper

@stream_logger
def fake_llm_stream(prompt):
    """Simulates streaming response from an LLM"""
    words = f"The answer to '{prompt}' is forty-two".split()
    for word in words:
        time.sleep(0.1)
        yield word

print("\n--- Streaming Pattern ---")
response = " ".join(fake_llm_stream("What is the meaning of life?"))
print(f"Full response: {response}")


print("\n✅ You've covered Decorators & Generators!")
