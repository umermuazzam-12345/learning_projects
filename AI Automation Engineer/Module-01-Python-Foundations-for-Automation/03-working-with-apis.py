"""
Module 1, Lesson 3: Working with APIs in Python
================================================
You've used fetch() and axios in JS. Python's requests library is
the equivalent, and aiohttp handles async HTTP like you'd use in Node.
"""

import json
import time
from typing import Optional

# =============================================================================
# 1. THE REQUESTS LIBRARY (Python's axios)
# =============================================================================
# Install: pip install requests
# JS axios:  const res = await axios.get(url, { headers })
# Python:    res = requests.get(url, headers=headers)

import requests

# --- GET Request ---
def basic_get_example():
    """Simple GET -- like fetch('url').then(r => r.json())"""
    response = requests.get("https://jsonplaceholder.typicode.com/posts/1")

    # Response object (similar properties to axios response)
    print(f"Status: {response.status_code}")   # axios: response.status
    print(f"Headers: {response.headers['content-type']}")
    print(f"JSON: {response.json()}")          # axios: response.data (auto-parsed)
    print(f"Raw text: {response.text[:100]}...") # axios: response.data (as string)

    # Check for errors (axios throws on 4xx/5xx; requests does NOT)
    response.raise_for_status()  # NOW it throws on 4xx/5xx


# --- POST Request ---
def basic_post_example():
    """POST with JSON body.
    JS:  axios.post(url, { title: 'foo', body: 'bar' })
    """
    payload = {"title": "foo", "body": "bar", "userId": 1}

    response = requests.post(
        "https://jsonplaceholder.typicode.com/posts",
        json=payload,  # auto-serializes + sets Content-Type header
        headers={"Authorization": "Bearer fake-token-123"},
        timeout=10,  # seconds -- always set a timeout!
    )
    print(f"Created: {response.json()}")
    return response.json()


# --- Other HTTP Methods ---
def other_methods():
    base = "https://jsonplaceholder.typicode.com"
    # PUT, PATCH, DELETE work the same way
    # requests.put(f"{base}/posts/1", json={...})
    # requests.patch(f"{base}/posts/1", json={"title": "updated"})
    # requests.delete(f"{base}/posts/1")


# =============================================================================
# 2. HANDLING JSON (Comparison with JS)
# =============================================================================

def json_handling():
    """
    JS:   JSON.parse(str)    -> object     |  JSON.stringify(obj) -> string
    Py:   json.loads(str)    -> dict       |  json.dumps(obj)     -> string
    HTTP: response.json()    -> dict       |  json=payload auto-sends JSON
    """
    # Parse JSON string
    json_string = '{"name": "Alice", "skills": ["python", "react"]}'
    data = json.loads(json_string)
    print(data["skills"])  # ['python', 'react']

    # Convert to JSON string
    obj = {"model": "gpt-4", "temperature": 0.7}
    json_str = json.dumps(obj, indent=2)
    print(json_str)

    # Nested access -- same as JS
    api_response = {
        "choices": [
            {"message": {"content": "Hello from the AI!"}}
        ]
    }
    content = api_response["choices"][0]["message"]["content"]
    print(content)


# =============================================================================
# 3. ERROR HANDLING FOR API CALLS
# =============================================================================

def robust_api_call(url: str, max_retries: int = 3) -> Optional[dict]:
    """Production-grade API call with retry logic.
    In MERN you'd use axios interceptors; in Python we do it manually
    or with the retry decorator from lesson 2."""
    for attempt in range(1, max_retries + 1):
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response.json()

        except requests.exceptions.Timeout:
            print(f"[Attempt {attempt}] Timeout -- retrying...")
        except requests.exceptions.ConnectionError:
            print(f"[Attempt {attempt}] Connection failed -- retrying...")
        except requests.exceptions.HTTPError as e:
            status = e.response.status_code
            if status == 429:  # Rate limited
                retry_after = int(e.response.headers.get("Retry-After", 5))
                print(f"[Attempt {attempt}] Rate limited. Waiting {retry_after}s...")
                time.sleep(retry_after)
            elif 500 <= status < 600:  # Server error -- worth retrying
                print(f"[Attempt {attempt}] Server error {status} -- retrying...")
            else:  # Client error (400, 401, 404) -- don't retry
                print(f"Client error {status}: {e}")
                return None
        except requests.exceptions.RequestException as e:
            print(f"Unexpected error: {e}")
            return None

        if attempt < max_retries:
            wait = 2 ** attempt  # exponential backoff: 2, 4, 8 seconds
            print(f"Waiting {wait}s before retry...")
            time.sleep(wait)

    print(f"Failed after {max_retries} attempts")
    return None


# =============================================================================
# 4. RATE LIMITING
# =============================================================================

class RateLimiter:
    """Simple rate limiter -- essential for AI API calls.
    OpenAI, Claude, etc. all have rate limits you must respect."""

    def __init__(self, calls_per_minute: int):
        self.calls_per_minute = calls_per_minute
        self.min_interval = 60.0 / calls_per_minute
        self.last_call_time = 0.0

    def wait_if_needed(self):
        """Block until enough time has passed since last call."""
        elapsed = time.time() - self.last_call_time
        if elapsed < self.min_interval:
            sleep_time = self.min_interval - elapsed
            time.sleep(sleep_time)
        self.last_call_time = time.time()

    def __call__(self, func):
        """Use as a decorator."""
        def wrapper(*args, **kwargs):
            self.wait_if_needed()
            return func(*args, **kwargs)
        return wrapper


# Usage as decorator
rate_limit = RateLimiter(calls_per_minute=30)

@rate_limit
def call_ai_api(prompt: str) -> str:
    """Each call automatically waits to respect rate limits."""
    # In real code: response = openai.chat.completions.create(...)
    return f"Response to: {prompt}"


# =============================================================================
# 5. PAGINATION (Like paginating MongoDB queries in Express)
# =============================================================================

def fetch_all_pages(base_url: str, per_page: int = 10) -> list[dict]:
    """Fetch all pages from a paginated API.
    Similar to what you'd do with skip/limit in MongoDB."""
    all_items = []
    page = 1

    while True:
        response = requests.get(
            base_url,
            params={"_page": page, "_limit": per_page},
            timeout=10,
        )
        response.raise_for_status()

        items = response.json()
        if not items:  # empty page means we're done
            break

        all_items.extend(items)
        print(f"Fetched page {page}: {len(items)} items")
        page += 1

    print(f"Total items: {len(all_items)}")
    return all_items


# Cursor-based pagination (like MongoDB cursor, used by many modern APIs)
def fetch_with_cursor(base_url: str) -> list[dict]:
    """Some APIs return a 'next_cursor' instead of page numbers."""
    all_items = []
    cursor = None

    while True:
        params = {"limit": 100}
        if cursor:
            params["cursor"] = cursor

        response = requests.get(base_url, params=params, timeout=10)
        data = response.json()

        all_items.extend(data.get("results", []))
        cursor = data.get("next_cursor")

        if not cursor:
            break

    return all_items


# =============================================================================
# 6. SESSIONS (Connection reuse -- like axios.create() base instance)
# =============================================================================

def session_example():
    """requests.Session persists settings across calls.
    JS equivalent: const api = axios.create({ baseURL, headers })"""
    session = requests.Session()
    session.headers.update({
        "Authorization": "Bearer your-api-key",
        "Content-Type": "application/json",
    })
    # Now every call made with `session` includes these headers
    # session.get("https://api.example.com/users")
    # session.post("https://api.example.com/users", json={...})
    return session


# =============================================================================
# 7. ASYNC HTTP WITH AIOHTTP (Like async fetch in Node)
# =============================================================================
# Install: pip install aiohttp
# This is how you'll make concurrent API calls -- critical for AI batch jobs.

import asyncio

# aiohttp is optional; we wrap the import
try:
    import aiohttp
    AIOHTTP_AVAILABLE = True
except ImportError:
    AIOHTTP_AVAILABLE = False


async def fetch_one(session, url: str) -> dict:
    """Single async GET request.
    JS equivalent: const res = await fetch(url); return await res.json();"""
    async with session.get(url) as response:
        return await response.json()


async def fetch_many_concurrent(urls: list[str]) -> list[dict]:
    """Fetch multiple URLs concurrently.
    JS: await Promise.all(urls.map(url => fetch(url).then(r => r.json())))"""
    if not AIOHTTP_AVAILABLE:
        print("Install aiohttp: pip install aiohttp")
        return []

    async with aiohttp.ClientSession() as session:
        tasks = [fetch_one(session, url) for url in urls]
        return await asyncio.gather(*tasks)


async def fetch_with_semaphore(urls: list[str], max_concurrent: int = 5) -> list:
    """Limit concurrency to avoid overwhelming the API.
    No direct JS equivalent -- you'd use p-limit or similar."""
    if not AIOHTTP_AVAILABLE:
        return []

    semaphore = asyncio.Semaphore(max_concurrent)
    results = []

    async def limited_fetch(session, url):
        async with semaphore:  # only N requests at a time
            async with session.get(url) as resp:
                return await resp.json()

    async with aiohttp.ClientSession() as session:
        tasks = [limited_fetch(session, url) for url in urls]
        results = await asyncio.gather(*tasks, return_exceptions=True)

    return [r for r in results if not isinstance(r, Exception)]


# =============================================================================
# PRACTICE EXERCISES
# =============================================================================
if __name__ == "__main__":
    print("=" * 60)
    print("WORKING WITH APIs -- RUNNING EXAMPLES")
    print("=" * 60)

    # Exercise 1: Basic GET
    print("\n--- GET Request ---")
    basic_get_example()

    # Exercise 2: POST
    print("\n--- POST Request ---")
    basic_post_example()

    # Exercise 3: JSON handling
    print("\n--- JSON Handling ---")
    json_handling()

    # Exercise 4: Robust API call with retries
    print("\n--- Robust API Call ---")
    data = robust_api_call("https://jsonplaceholder.typicode.com/posts/1")
    if data:
        print(f"Got post: {data['title'][:50]}...")

    # Exercise 5: Pagination
    print("\n--- Pagination ---")
    posts = fetch_all_pages(
        "https://jsonplaceholder.typicode.com/posts",
        per_page=25,
    )

    # Exercise 6: Async concurrent fetch
    print("\n--- Async HTTP ---")
    urls = [
        f"https://jsonplaceholder.typicode.com/posts/{i}"
        for i in range(1, 6)
    ]
    results = asyncio.run(fetch_many_concurrent(urls))
    for r in results:
        if isinstance(r, dict):
            print(f"  Post {r.get('id')}: {r.get('title', 'N/A')[:40]}...")

    print("\n--- Practice Challenges ---")
    print("1. Build an API client class with built-in retry + rate limiting")
    print("2. Fetch all 100 posts, then fetch comments for each concurrently")
    print("3. Create a wrapper that caches API responses to a JSON file")
